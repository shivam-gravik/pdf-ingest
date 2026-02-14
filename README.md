# pdf-ingest

PDF ingestion and OCR pipeline that extracts text, images, and tables from PDFs and outputs structured JSONL for RAG systems.

## Features

- Extracts embedded text from PDF pages via PyMuPDF
- Extracts images and runs OCR (Tesseract) to capture text within images
- Extracts tables with cell-level data and markdown representation
- Classifies pages as `text_only`, `image_only`, `mixed`, or `blank`
- Outputs one JSONL file per PDF (one JSON line per page)
- Separate JSONL sidecar files for images and tables
- Configurable via YAML config file and CLI arguments
- Image preprocessing (grayscale, sharpen, threshold) for improved OCR accuracy

## Prerequisites

- Python 3.10+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on the system
- [Conda](https://docs.conda.io/) for environment management

### Install Tesseract

```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt install tesseract-ocr

# For additional languages
brew install tesseract-lang          # macOS
sudo apt install tesseract-ocr-all   # Ubuntu
```

## Setup

```bash
# Create conda environment
conda create -n pdf-ingest python=3.10 -y
conda activate pdf-ingest

# Install dependencies
pip install pymupdf pytesseract pillow pydantic pyyaml loguru tqdm

# Install dev dependencies
pip install pytest pytest-cov ruff
```

## Usage

Place PDF files in the `input/` directory and run:

```bash
conda run -n pdf-ingest python -m pdf_ingest.cli
```

### CLI Options

```
pdf-ingest [OPTIONS]

Options:
  --input-dir DIR         Directory containing PDF files (default: ./input)
  --output-dir DIR        Directory for JSONL output (default: ./output)
  --config PATH           Path to YAML configuration file
  --log-level LEVEL       DEBUG | INFO | WARNING | ERROR (default: INFO)
  --log-file PATH         Path to log file
  --max-workers N         Number of parallel workers (default: 1)
  --skip-blank-pages      Skip blank pages in output
  --image-dpi N           DPI for image extraction (default: 200)
  --no-tables             Disable table extraction

OCR Options:
  --ocr-lang LANG         Tesseract language(s) (default: eng)
  --ocr-psm N             Page segmentation mode (default: 6)
  --ocr-oem N             OCR engine mode (default: 3)
  --ocr-timeout N         OCR timeout in seconds (default: 30)
```

### Examples

```bash
# Basic usage
conda run -n pdf-ingest python -m pdf_ingest.cli

# Custom input/output dirs
conda run -n pdf-ingest python -m pdf_ingest.cli --input-dir ./pdfs --output-dir ./results

# Skip blank pages, higher DPI
conda run -n pdf-ingest python -m pdf_ingest.cli --skip-blank-pages --image-dpi 300

# Use custom config
conda run -n pdf-ingest python -m pdf_ingest.cli --config config/custom.yaml
```

## Configuration

Default config at `config/default.yaml`:

```yaml
input_dir: "./input"
output_dir: "./output"
log_level: "INFO"
skip_blank_pages: false
image_dpi: 200
max_workers: 1
extract_tables: true

ocr:
  lang: "eng"
  psm: 6
  oem: 3
  timeout: 30
  min_image_width: 50
  min_image_height: 50
  preprocess: true
```

CLI arguments override config file values.

## Output Format

### Directory Structure

```
output/
  <pdf_name>.jsonl           # One JSON line per page
  images/<pdf_name>.jsonl    # One JSON line per extracted image
  tables/<pdf_name>.jsonl    # One JSON line per extracted table
```

### Page Record (`output/*.jsonl`)

Each line is a JSON object with:

| Field | Type | Description |
|-------|------|-------------|
| `page_number` | int | 1-indexed page number |
| `source_file` | string | PDF filename |
| `text` | string | Raw text extracted from PDF text layer |
| `images` | array | Extracted images with `ocr_text`, `ocr_confidence`, `bbox` |
| `tables` | array | Extracted tables with `cells`, `header`, `markdown` |
| `combined_text` | string | Raw text + OCR text merged |
| `page_type` | string | `text_only` \| `image_only` \| `mixed` \| `blank` |
| `metadata` | object | `image_count`, `table_count`, `text_length`, etc. |
| `processing` | object | `ocr_engine`, `ocr_lang`, `processing_time_ms` |

## Project Structure

```
src/pdf_ingest/
  __init__.py            # Package root, __version__
  cli.py                 # CLI entry point and argument parsing
  config.py              # PipelineConfig, OCRConfig (Pydantic), YAML loading
  models.py              # PageResult, PageType, ImageRegion, TableRegion
  exceptions.py          # PDFIngestError, CorruptPDFError, OCRError, ConfigError
  pdf_reader.py          # PDFReader — opens PDF via PyMuPDF, yields pages
  image_extractor.py     # ImageExtractor — converts raw image bytes to PIL Images
  ocr.py                 # OCREngine — Tesseract wrapper with preprocessing
  pipeline.py            # Pipeline orchestration
  writer.py              # JSONLWriter — serializes PageResult to .jsonl
  logging_setup.py       # Loguru configuration
config/
  default.yaml           # Default pipeline config
tests/
  conftest.py            # Pytest fixtures
  test_config.py
  test_models.py
  test_pipeline.py
  test_writer.py
  test_cli.py
```

## Pipeline Flow

```
PDF files (input/)
  --> PDFReader (PyMuPDF: extract text + raw images per page)
    --> ImageExtractor (convert raw bytes to PIL Images)
      --> OCREngine (Tesseract: preprocess + extract text from images)
    --> JSONLWriter (serialize PageResult to .jsonl files)
```

## Development

```bash
# Lint
conda run -n pdf-ingest ruff check src/

# Run tests
conda run -n pdf-ingest pytest

# Run tests with coverage
conda run -n pdf-ingest pytest --cov=pdf_ingest
```
