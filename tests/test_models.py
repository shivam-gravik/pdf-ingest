from pdf_ingest.models import ImageRegion, PageMetadata, PageResult, PageType, ProcessingInfo


def test_page_type_values():
    assert PageType.TEXT_ONLY == "text_only"
    assert PageType.IMAGE_ONLY == "image_only"
    assert PageType.MIXED == "mixed"
    assert PageType.BLANK == "blank"


def test_page_result_defaults():
    pr = PageResult(page_number=1, source_file="a.pdf", source_path="/a.pdf")
    assert pr.page_type == PageType.BLANK
    assert pr.text == ""
    assert pr.images == []
    assert pr.combined_text == ""


def test_page_result_serialization():
    pr = PageResult(
        page_number=1,
        source_file="a.pdf",
        source_path="/a.pdf",
        text="hello",
        page_type=PageType.TEXT_ONLY,
    )
    d = pr.model_dump()
    assert d["page_number"] == 1
    assert d["text"] == "hello"
    assert d["page_type"] == "text_only"
    assert "metadata" in d
    assert "processing" in d


def test_image_region_defaults():
    ir = ImageRegion(image_index=0)
    assert ir.ocr_text == ""
    assert ir.bbox == []
    assert ir.ocr_confidence is None


def test_processing_info_defaults():
    pi = ProcessingInfo()
    assert pi.ocr_engine == "tesseract"
    assert pi.pdf_parser == "pymupdf"
    assert pi.errors == []
