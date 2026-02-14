# pdf-ingest

PDF ingestion and OCR pipeline that extracts text + images from PDFs and outputs structured JSONL for RAG systems.

## Tech Stack

- **Python 3.10+** with **Poetry** for dependency management
- **PyMuPDF (fitz)** — PDF parsing, text/image extraction
- **Tesseract (pytesseract)** — OCR on embedded images
- **Pillow** — image preprocessing (grayscale, sharpen, threshold)
- **Pydantic v2** — config and data models
- **PyYAML** — config file loading
- **Loguru** — logging
- **tqdm** — progress bars

## Project Structure

```
src/pdf_ingest/
  __init__.py          # package root, __version__
  config.py            # PipelineConfig, OCRConfig (Pydantic), YAML loading, CLI override merging
  models.py            # PageResult, PageType, ImageRegion, PageMetadata, ProcessingInfo
  exceptions.py        # PDFIngestError, CorruptPDFError, OCRError, ConfigError
  pdf_reader.py        # PDFReader — opens PDF via PyMuPDF, yields pages, extracts text/images
  image_extractor.py   # ImageExtractor — converts raw image bytes to PIL Images
  ocr.py               # OCREngine — Tesseract wrapper with preprocessing, returns (text, confidence)
  writer.py            # JSONLWriter — serializes PageResult list to .jsonl files
config/
  default.yaml         # default pipeline config
tests/                 # (empty — tests not yet written)
```

## Key Patterns

- **Config**: YAML file loaded into `PipelineConfig` (Pydantic). CLI args merged via `merge_cli_overrides()` with `ocr_` prefix for nested OCR fields.
- **Pipeline flow**: PDFReader → ImageExtractor → OCREngine → JSONLWriter
- **Output**: one `.jsonl` file per PDF, one JSON line per page (`PageResult`)
- **Page classification**: `PageType` enum — `text_only`, `image_only`, `mixed`, `blank`
- **PDFReader** is a context manager (`with` statement)
- **Entry point**: `pdf_ingest.cli:main` (not yet implemented)

## Dev Tools

- **Linter**: `ruff` (line-length 120, target py310)
- **Tests**: `pytest` + `pytest-cov` (no tests written yet)
- **Run linter**: `poetry run ruff check src/`
- **Run tests**: `poetry run pytest`

## Conventions

- Use `Path` objects for filesystem operations
- Pydantic `model_dump()` for serialization (not `.dict()`)
- Exceptions inherit from `PDFIngestError`
- OCR returns `(text, confidence)` tuples; confidence is 0–1 float or None
- **Always use conda** for Python package and environment management (not uv/pip/venv)
  - Env name: `pdf-ingest`
  - Run tools via: `conda run -n pdf-ingest <tool>`
