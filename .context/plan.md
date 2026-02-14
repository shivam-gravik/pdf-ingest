# Implementation Plan — PDF Ingest Pipeline

## Current State (What's Built)
All foundational components exist:
- [x] PDF reading via PyMuPDF (`pdf_reader.py`)
- [x] Image extraction from PDF pages (`image_extractor.py`)
- [x] OCR via Tesseract (`ocr.py`)
- [x] Pydantic data models for page results (`models.py`)
- [x] JSONL writer — 1 JSONL per PDF (`writer.py`)
- [x] YAML config loading with CLI override support (`config.py`)
- [x] Custom exceptions (`exceptions.py`)

## What's Missing (To Build)

### Phase 1: Pipeline Orchestrator (`pipeline.py`)
The core piece that ties everything together. Should:
1. Accept a `PipelineConfig`
2. Discover all PDFs in `input_dir`
3. For each PDF:
   a. Open with `PDFReader`
   b. Iterate pages
   c. Extract text via `PDFReader.get_page_text()`
   d. Extract images via `ImageExtractor.extract_from_page()`
   e. OCR each image via `OCREngine.extract_text()`
   f. Build `PageResult` with combined text (raw text + OCR text)
   g. Classify `PageType` (text_only / image_only / mixed / blank)
   h. Populate `PageMetadata` and `ProcessingInfo`
4. Write all `PageResult`s to JSONL via `JSONLWriter.write_all()`
5. Handle errors gracefully (skip corrupt PDFs, log OCR failures)
6. Support `skip_blank_pages` config option
7. Log progress with Loguru + tqdm

### Phase 2: CLI (`cli.py`)
- Entry point referenced in `pyproject.toml` as `pdf-ingest = "pdf_ingest.cli:main"`
- Use argparse (or click) to expose:
  - `--input-dir` / `--output-dir`
  - `--config` (path to YAML)
  - `--log-level`
  - `--max-workers`
  - OCR overrides (`--ocr-lang`, `--ocr-psm`, etc.)
- Load config → merge CLI overrides → run pipeline

### Phase 3: Logging Setup
- Initialize Loguru based on `PipelineConfig.log_level` and optional `log_file`
- Add structured logging throughout the pipeline

### Phase 4: Multi-worker Support
- `max_workers` in config suggests parallel processing
- Use `concurrent.futures.ProcessPoolExecutor` to process multiple PDFs concurrently
- Each PDF is independent, so parallelism is at the PDF level

### Phase 5: Tests
- Unit tests for each component
- Integration test with a sample PDF
- Test edge cases: blank pages, image-only pages, corrupt PDFs, large files

## JSONL Output Schema (per line)
```json
{
  "page_number": 1,
  "source_file": "deck.pdf",
  "source_path": "/abs/path/to/deck.pdf",
  "text": "raw extracted text from text layer",
  "images": [
    {
      "image_index": 0,
      "ocr_text": "text from OCR",
      "bbox": [x0, y0, x1, y1],
      "width": 800,
      "height": 600,
      "ocr_confidence": 0.85
    }
  ],
  "combined_text": "raw text + all OCR text merged",
  "page_type": "mixed",
  "metadata": {
    "has_images": true,
    "image_count": 1,
    "text_length": 450,
    "ocr_text_length": 120,
    "is_blank": false
  },
  "processing": {
    "extracted_at": "2026-02-13T10:00:00Z",
    "ocr_engine": "tesseract",
    "ocr_lang": "eng",
    "pdf_parser": "pymupdf",
    "processing_time_ms": 1250,
    "errors": []
  }
}
```

## Recommended Build Order
1. `pipeline.py` — Orchestrator (core, highest priority)
2. `cli.py` — CLI entry point
3. Logging integration
4. Multi-worker support
5. Tests
