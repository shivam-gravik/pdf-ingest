"""PDF ingestion and OCR pipeline for RAG."""

__version__ = "0.1.0"

from pdf_ingest.config import OCRConfig, PipelineConfig, load_config
from pdf_ingest.models import ImageEntry, PageResult, PageType, TableEntry, TableRegion
from pdf_ingest.pipeline import PipelineResult, run_pipeline

__all__ = [
    "ImageEntry",
    "OCRConfig",
    "PageResult",
    "PageType",
    "PipelineConfig",
    "PipelineResult",
    "TableEntry",
    "TableRegion",
    "load_config",
    "run_pipeline",
]
