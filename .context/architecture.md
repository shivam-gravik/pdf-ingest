# Architecture & File Map

## Source: `src/pdf_ingest/`

### config.py
- `OCRConfig` — Tesseract settings (lang, psm, oem, timeout, min image dims, preprocess toggle)
- `PipelineConfig` — Top-level config (input/output dirs, OCR config, log level, max_workers, skip_blank_pages, image_dpi)
- `load_config()` — Loads from YAML, defaults for missing fields
- `merge_cli_overrides()` — Overrides config fields from CLI args (supports nested `ocr_*` prefix)

### models.py
- `PageType` enum — text_only, image_only, mixed, blank
- `ImageRegion` — Per-image data (index, ocr_text, bbox, dimensions, confidence)
- `PageMetadata` — Page stats (has_images, image_count, text_length, ocr_text_length, is_blank)
- `ProcessingInfo` — Processing metadata (extracted_at, ocr_engine, pdf_parser, processing_time_ms, errors)
- `PageResult` — Full page output (page_number, source_file, source_path, text, images[], combined_text, page_type, metadata, processing)

### exceptions.py
- `PDFIngestError` (base), `CorruptPDFError`, `OCRError`, `ConfigError`

### pdf_reader.py
- `PDFReader` — Context manager wrapping PyMuPDF. Methods: `iter_pages()`, `get_page_text()`, `get_page_images()`, `_get_image_bbox()`

### image_extractor.py
- `ImageExtractor` — Converts raw image bytes to PIL Images. `bytes_to_pil()`, `extract_from_page()` (with min dimension filtering)

### ocr.py
- `OCREngine` — Tesseract wrapper. `extract_text()` returns (text, confidence). `preprocess_image()` does grayscale→sharpen→threshold. `is_valid_size()` check.

### writer.py
- `JSONLWriter` — Writes `PageResult` objects as JSONL. `get_output_path()` maps `deck.pdf` → `deck.jsonl`. `write_all()` writes all pages for one PDF.

## Config: `config/default.yaml`
- Default pipeline configuration

## Missing / Not Yet Built
- **CLI** (`cli.py`) — Referenced in pyproject.toml but doesn't exist
- **Pipeline orchestrator** — No main pipeline tying the components together
- **Tests** — `tests/` directory is empty
- **Logging setup** — Loguru configured in config but no logging integration yet
