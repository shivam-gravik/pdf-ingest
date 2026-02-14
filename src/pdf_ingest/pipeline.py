from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from loguru import logger
from tqdm import tqdm

from pdf_ingest.config import PipelineConfig
from pdf_ingest.exceptions import CorruptPDFError
from pdf_ingest.image_extractor import ImageExtractor
from pdf_ingest.models import ImageRegion, PageMetadata, PageResult, PageType, ProcessingInfo, TableRegion
from pdf_ingest.ocr import OCREngine
from pdf_ingest.pdf_reader import PDFReader
from pdf_ingest.writer import JSONLWriter


class PipelineResult:
    """Summary of a full pipeline run."""

    def __init__(self):
        self.total_pdfs: int = 0
        self.processed_pdfs: int = 0
        self.failed_pdfs: int = 0
        self.total_pages: int = 0
        self.skipped_blank: int = 0
        self.errors: list[str] = []

    def __repr__(self) -> str:
        return (
            f"PipelineResult(processed={self.processed_pdfs}/{self.total_pdfs}, "
            f"pages={self.total_pages}, failed={self.failed_pdfs}, skipped_blank={self.skipped_blank})"
        )


def discover_pdfs(input_dir: str | Path) -> list[Path]:
    """Find all .pdf files in input_dir (non-recursive). Returns sorted list."""
    d = Path(input_dir)
    if not d.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {d}")
    pdfs = sorted(d.glob("*.pdf"))
    logger.info("Discovered {} PDF(s) in {}", len(pdfs), d)
    return pdfs


def classify_page(has_text: bool, has_images: bool) -> PageType:
    """Determine PageType from presence of text and images."""
    if has_text and has_images:
        return PageType.MIXED
    if has_text:
        return PageType.TEXT_ONLY
    if has_images:
        return PageType.IMAGE_ONLY
    return PageType.BLANK


def process_page(
    reader: PDFReader,
    page,
    page_number: int,
    pdf_path: Path,
    ocr_engine: OCREngine,
    config: PipelineConfig,
) -> PageResult:
    """Process a single PDF page: extract text, extract images, OCR images, build PageResult."""
    start_ms = time.perf_counter_ns() // 1_000_000
    errors: list[str] = []

    # Extract text from text layer
    raw_text = reader.get_page_text(page)

    # Extract images via ImageExtractor
    image_data_list = ImageExtractor.extract_from_page(
        reader, page, min_width=config.ocr.min_image_width, min_height=config.ocr.min_image_height
    )

    # OCR each image
    image_regions: list[ImageRegion] = []
    all_ocr_text_parts: list[str] = []

    for img_data in image_data_list:
        ocr_text = ""
        ocr_confidence = None
        try:
            ocr_text, ocr_confidence = ocr_engine.extract_text(img_data["pil_image"])
        except Exception as e:
            err_msg = f"OCR failed for image {img_data['index']} on page {page_number}: {e}"
            logger.warning(err_msg)
            errors.append(err_msg)

        if ocr_text:
            all_ocr_text_parts.append(ocr_text)

        image_regions.append(
            ImageRegion(
                image_index=img_data["index"],
                ocr_text=ocr_text,
                bbox=img_data["bbox"],
                width=img_data["width"],
                height=img_data["height"],
                ocr_confidence=ocr_confidence,
            )
        )

    # Extract tables
    table_regions: list[TableRegion] = []
    if config.extract_tables:
        raw_tables = reader.get_page_tables(page)
        for tbl in raw_tables:
            table_regions.append(TableRegion(
                table_index=tbl["table_index"],
                bbox=tbl["bbox"],
                row_count=tbl["row_count"],
                col_count=tbl["col_count"],
                cells=tbl["cells"],
                header=tbl["header"],
                markdown=tbl["markdown"],
            ))

    # Build combined_text
    ocr_text_combined = " ".join(all_ocr_text_parts)
    parts = [p for p in [raw_text, ocr_text_combined] if p.strip()]
    combined_text = "\n\n".join(parts)

    # Classify page type
    has_text = bool(raw_text.strip())
    has_images = len(image_regions) > 0
    page_type = classify_page(has_text, has_images)

    # Build cross-reference IDs
    pdf_stem = pdf_path.stem
    table_ids = [f"{pdf_stem}_p{page_number}_t{tr.table_index}" for tr in table_regions]
    image_ids = [f"{pdf_stem}_p{page_number}_i{ir.image_index}" for ir in image_regions]

    # Build metadata
    metadata = PageMetadata(
        has_images=has_images,
        image_count=len(image_regions),
        has_tables=len(table_regions) > 0,
        table_count=len(table_regions),
        text_length=len(raw_text),
        ocr_text_length=len(ocr_text_combined),
        is_blank=(page_type == PageType.BLANK),
    )

    # Build processing info
    elapsed_ms = (time.perf_counter_ns() // 1_000_000) - start_ms
    processing = ProcessingInfo(
        extracted_at=datetime.now(timezone.utc).isoformat(),
        ocr_engine="tesseract",
        ocr_lang=config.ocr.lang,
        pdf_parser="pymupdf",
        processing_time_ms=elapsed_ms,
        errors=errors,
    )

    return PageResult(
        page_number=page_number,
        source_file=pdf_path.name,
        source_path=str(pdf_path.resolve()),
        text=raw_text,
        images=image_regions,
        tables=table_regions,
        combined_text=combined_text,
        page_type=page_type,
        metadata=metadata,
        processing=processing,
        table_ids=table_ids,
        image_ids=image_ids,
    )


def process_single_pdf(pdf_path: Path, config: PipelineConfig) -> tuple[list[PageResult], int]:
    """
    Process one PDF end-to-end.
    Returns (page_results, skipped_blank_count).
    Raises CorruptPDFError if the PDF cannot be opened.
    """
    ocr_engine = OCREngine(config.ocr)
    results: list[PageResult] = []
    skipped = 0

    with PDFReader(pdf_path) as reader:
        logger.info("Processing {} ({} pages)", pdf_path.name, reader.page_count)

        for page_number, page in enumerate(reader.iter_pages(), start=1):
            page_result = process_page(reader, page, page_number, pdf_path, ocr_engine, config)

            if config.skip_blank_pages and page_result.page_type == PageType.BLANK:
                logger.debug("Skipping blank page {} in {}", page_number, pdf_path.name)
                skipped += 1
                continue

            results.append(page_result)

    return results, skipped


def _process_and_write_pdf(pdf_path_str: str, config_dict: dict) -> dict:
    """
    Worker function for ProcessPoolExecutor.
    Accepts serialized args to avoid pickling issues across process boundaries.
    Returns summary dict.
    """
    pdf_path = Path(pdf_path_str)
    config = PipelineConfig(**config_dict)

    try:
        pages, skipped = process_single_pdf(pdf_path, config)
        writer = JSONLWriter(config.output_dir)
        writer.write_modal_outputs(pdf_path.name, pages)
        writer.write_all(pdf_path.name, pages)
        return {"pdf_name": pdf_path.name, "page_count": len(pages), "skipped": skipped, "error": None}
    except Exception as e:
        return {"pdf_name": pdf_path.name, "page_count": 0, "skipped": 0, "error": str(e)}


def run_pipeline(config: PipelineConfig) -> PipelineResult:
    """Main entry point. Discovers PDFs, processes each, writes JSONL."""
    result = PipelineResult()
    pdf_paths = discover_pdfs(config.input_dir)
    result.total_pdfs = len(pdf_paths)

    if not pdf_paths:
        logger.warning("No PDF files found in {}", config.input_dir)
        return result

    if config.max_workers > 1:
        _run_parallel(pdf_paths, config, result)
    else:
        _run_sequential(pdf_paths, config, result)

    logger.info("Pipeline complete: {}", result)
    return result


def _run_sequential(pdf_paths: list[Path], config: PipelineConfig, result: PipelineResult) -> None:
    """Process PDFs one at a time."""
    writer = JSONLWriter(config.output_dir)

    for pdf_path in tqdm(pdf_paths, desc="Processing PDFs", unit="pdf"):
        try:
            pages, skipped = process_single_pdf(pdf_path, config)
            writer.write_modal_outputs(pdf_path.name, pages)
            output_path = writer.write_all(pdf_path.name, pages)
            result.processed_pdfs += 1
            result.total_pages += len(pages)
            result.skipped_blank += skipped
            logger.info("Wrote {} pages to {}", len(pages), output_path)
        except CorruptPDFError as e:
            result.failed_pdfs += 1
            result.errors.append(str(e))
            logger.error("Skipping corrupt PDF {}: {}", pdf_path.name, e)
        except Exception as e:
            result.failed_pdfs += 1
            result.errors.append(f"{pdf_path.name}: {e}")
            logger.error("Unexpected error processing {}: {}", pdf_path.name, e)


def _run_parallel(pdf_paths: list[Path], config: PipelineConfig, result: PipelineResult) -> None:
    """Process PDFs in parallel using ProcessPoolExecutor."""
    config_dict = config.model_dump()

    with ProcessPoolExecutor(max_workers=config.max_workers) as executor:
        futures = {executor.submit(_process_and_write_pdf, str(p), config_dict): p for p in pdf_paths}

        for future in tqdm(as_completed(futures), total=len(futures), desc="Processing PDFs", unit="pdf"):
            summary = future.result()
            if summary["error"]:
                result.failed_pdfs += 1
                result.errors.append(summary["error"])
                logger.error("Failed {}: {}", summary["pdf_name"], summary["error"])
            else:
                result.processed_pdfs += 1
                result.total_pages += summary["page_count"]
                result.skipped_blank += summary["skipped"]
                logger.info("Completed {} ({} pages)", summary["pdf_name"], summary["page_count"])
