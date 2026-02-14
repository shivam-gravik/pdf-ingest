from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class PageType(str, Enum):
    TEXT_ONLY = "text_only"
    IMAGE_ONLY = "image_only"
    MIXED = "mixed"
    BLANK = "blank"


class ImageRegion(BaseModel):
    image_index: int
    ocr_text: str = ""
    bbox: list[float] = Field(default_factory=list)
    width: int = 0
    height: int = 0
    ocr_confidence: Optional[float] = None


class TableRegion(BaseModel):
    table_index: int
    bbox: list[float] = Field(default_factory=list)
    row_count: int = 0
    col_count: int = 0
    cells: list[list[str]] = Field(default_factory=list)
    header: list[str] = Field(default_factory=list)
    markdown: str = ""


class TableEntry(BaseModel):
    """One line in tables/*.jsonl — represents a single extracted table."""
    id: str
    source_file: str
    source_path: str
    page_number: int
    main_jsonl: str
    table_index: int
    bbox: list[float] = Field(default_factory=list)
    row_count: int = 0
    col_count: int = 0
    cells: list[list[str]] = Field(default_factory=list)
    header: list[str] = Field(default_factory=list)
    markdown: str = ""


class ImageEntry(BaseModel):
    """One line in images/*.jsonl — represents a single extracted image."""
    id: str
    source_file: str
    source_path: str
    page_number: int
    main_jsonl: str
    image_index: int
    bbox: list[float] = Field(default_factory=list)
    width: int = 0
    height: int = 0
    ocr_text: str = ""
    ocr_confidence: Optional[float] = None


class PageMetadata(BaseModel):
    has_images: bool = False
    image_count: int = 0
    has_tables: bool = False
    table_count: int = 0
    text_length: int = 0
    ocr_text_length: int = 0
    is_blank: bool = False


class ProcessingInfo(BaseModel):
    extracted_at: str = ""
    ocr_engine: str = "tesseract"
    ocr_lang: str = "eng"
    pdf_parser: str = "pymupdf"
    processing_time_ms: int = 0
    errors: list[str] = Field(default_factory=list)


class PageResult(BaseModel):
    page_number: int
    source_file: str
    source_path: str
    text: str = ""
    images: list[ImageRegion] = Field(default_factory=list)
    tables: list[TableRegion] = Field(default_factory=list)
    combined_text: str = ""
    page_type: PageType = PageType.BLANK
    metadata: PageMetadata = Field(default_factory=PageMetadata)
    processing: ProcessingInfo = Field(default_factory=ProcessingInfo)
    table_ids: list[str] = Field(default_factory=list)
    image_ids: list[str] = Field(default_factory=list)
    tables_jsonl: Optional[str] = None
    images_jsonl: Optional[str] = None
