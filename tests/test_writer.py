import json

from pdf_ingest.models import PageResult
from pdf_ingest.writer import JSONLWriter


def test_get_output_path(tmp_path):
    writer = JSONLWriter(tmp_path)
    assert writer.get_output_path("deck.pdf") == tmp_path / "deck.jsonl"
    assert writer.get_output_path("report.pdf") == tmp_path / "report.jsonl"


def test_write_all_creates_file(tmp_path):
    writer = JSONLWriter(tmp_path)
    page = PageResult(page_number=1, source_file="t.pdf", source_path="/t.pdf", text="hello")
    path = writer.write_all("t.pdf", [page])
    assert path.exists()
    lines = path.read_text().strip().split("\n")
    assert len(lines) == 1
    data = json.loads(lines[0])
    assert data["text"] == "hello"
    assert data["page_number"] == 1


def test_write_all_multiple_pages(tmp_path):
    writer = JSONLWriter(tmp_path)
    pages = [
        PageResult(page_number=i, source_file="m.pdf", source_path="/m.pdf", text=f"page {i}")
        for i in range(1, 4)
    ]
    path = writer.write_all("m.pdf", pages)
    lines = path.read_text().strip().split("\n")
    assert len(lines) == 3
    for i, line in enumerate(lines, start=1):
        data = json.loads(line)
        assert data["page_number"] == i


def test_write_all_creates_output_dir(tmp_path):
    output_dir = tmp_path / "nested" / "output"
    writer = JSONLWriter(output_dir)
    page = PageResult(page_number=1, source_file="t.pdf", source_path="/t.pdf")
    path = writer.write_all("t.pdf", [page])
    assert output_dir.exists()
    assert path.exists()
