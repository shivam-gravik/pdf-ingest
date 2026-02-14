import json
from pathlib import Path
from typing import Optional

from pdf_ingest.models import ImageEntry, PageResult, TableEntry


class JSONLWriter:
    """Writes PageResult objects as JSONL lines, with optional modal subdirectories."""

    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def get_output_path(self, source_filename: str) -> Path:
        """Map 'deck.pdf' -> output_dir/deck.jsonl"""
        stem = Path(source_filename).stem
        return self.output_dir / f"{stem}.jsonl"

    def _get_modal_output_path(self, source_filename: str, modality: str) -> Path:
        """Map 'deck.pdf' -> output_dir/{modality}/deck.jsonl"""
        stem = Path(source_filename).stem
        modal_dir = self.output_dir / modality
        modal_dir.mkdir(parents=True, exist_ok=True)
        return modal_dir / f"{stem}.jsonl"

    def write_page(self, file_handle, page_result: PageResult) -> None:
        """Serialize one PageResult as JSON and write as a line."""
        line = json.dumps(page_result.model_dump(), ensure_ascii=False)
        file_handle.write(line + "\n")

    def write_all(self, source_filename: str, pages: list[PageResult]) -> Path:
        """Write all pages for a PDF to a JSONL file. Returns output path."""
        output_path = self.get_output_path(source_filename)
        with open(output_path, "w", encoding="utf-8") as f:
            for page in pages:
                self.write_page(f, page)
        return output_path

    def write_modal_outputs(
        self, source_filename: str, pages: list[PageResult]
    ) -> tuple[Optional[Path], Optional[Path]]:
        """Write tables/*.jsonl and images/*.jsonl for the given pages.

        Mutates pages in-place to set tables_jsonl/images_jsonl cross-reference paths.
        Call this BEFORE write_all() so the main JSONL includes the cross-ref paths.
        Returns (tables_path_or_None, images_path_or_None).
        """
        pdf_stem = Path(source_filename).stem
        main_jsonl_name = f"{pdf_stem}.jsonl"

        table_entries: list[TableEntry] = []
        image_entries: list[ImageEntry] = []

        for page in pages:
            for tid, tbl in zip(page.table_ids, page.tables):
                table_entries.append(TableEntry(
                    id=tid,
                    source_file=page.source_file,
                    source_path=page.source_path,
                    page_number=page.page_number,
                    main_jsonl=main_jsonl_name,
                    table_index=tbl.table_index,
                    bbox=tbl.bbox,
                    row_count=tbl.row_count,
                    col_count=tbl.col_count,
                    cells=tbl.cells,
                    header=tbl.header,
                    markdown=tbl.markdown,
                ))

            for iid, img in zip(page.image_ids, page.images):
                image_entries.append(ImageEntry(
                    id=iid,
                    source_file=page.source_file,
                    source_path=page.source_path,
                    page_number=page.page_number,
                    main_jsonl=main_jsonl_name,
                    image_index=img.image_index,
                    bbox=img.bbox,
                    width=img.width,
                    height=img.height,
                    ocr_text=img.ocr_text,
                    ocr_confidence=img.ocr_confidence,
                ))

        tables_path = None
        if table_entries:
            tables_path = self._get_modal_output_path(source_filename, "tables")
            with open(tables_path, "w", encoding="utf-8") as f:
                for entry in table_entries:
                    f.write(json.dumps(entry.model_dump(), ensure_ascii=False) + "\n")

        images_path = None
        if image_entries:
            images_path = self._get_modal_output_path(source_filename, "images")
            with open(images_path, "w", encoding="utf-8") as f:
                for entry in image_entries:
                    f.write(json.dumps(entry.model_dump(), ensure_ascii=False) + "\n")

        # Set cross-reference paths on PageResult objects
        tables_rel = f"tables/{pdf_stem}.jsonl" if tables_path else None
        images_rel = f"images/{pdf_stem}.jsonl" if images_path else None
        for page in pages:
            page.tables_jsonl = tables_rel if page.table_ids else None
            page.images_jsonl = images_rel if page.image_ids else None

        return tables_path, images_path
