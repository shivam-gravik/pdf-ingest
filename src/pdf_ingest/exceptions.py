class PDFIngestError(Exception):
    """Base exception for pdf-ingest."""


class CorruptPDFError(PDFIngestError):
    """PDF file cannot be opened or parsed."""


class OCRError(PDFIngestError):
    """OCR processing failed for an image."""


class ConfigError(PDFIngestError):
    """Configuration is invalid."""
