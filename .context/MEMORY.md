# PDF-Ingest Project Memory

## Project Overview
- **Purpose**: PDF ingestion layer for a RAG (Retrieval-Augmented Generation) system
- **Use case**: Parse multiple PDFs (some with infographics) and store each as a separate JSONL file
- **Location**: `/Users/shivamjaiswal/workspace/pdf-ingest/`
- **Python version**: 3.10+, managed with Poetry

## Key Requirements
1. Parse PDFs including pages with infographics/images
2. OCR images embedded in PDFs (using Tesseract)
3. Output: one `.jsonl` file per PDF (e.g., `deck.pdf` -> `deck.jsonl`)
4. Each line in JSONL = one page's data (text + OCR'd image text)
5. Feeds downstream into a RAG pipeline

## Architecture & Key Files
- See [architecture.md](architecture.md) for detailed file descriptions
- See [plan.md](plan.md) for implementation plan and what's remaining

## Tech Stack
- **PDF parsing**: PyMuPDF (fitz)
- **OCR**: Tesseract via pytesseract
- **Image handling**: Pillow
- **Data models**: Pydantic v2
- **Config**: YAML + Pydantic
- **Logging**: Loguru
- **Progress**: tqdm
- **Linting**: Ruff
- **Testing**: pytest + pytest-cov
