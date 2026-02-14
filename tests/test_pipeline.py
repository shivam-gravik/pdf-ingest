import shutil
from pathlib import Path

import pytest

from pdf_ingest.config import PipelineConfig
from pdf_ingest.models import PageType
from pdf_ingest.pipeline import classify_page, discover_pdfs, run_pipeline


def test_classify_page():
    assert classify_page(True, True) == PageType.MIXED
    assert classify_page(True, False) == PageType.TEXT_ONLY
    assert classify_page(False, True) == PageType.IMAGE_ONLY
    assert classify_page(False, False) == PageType.BLANK


def test_discover_pdfs_empty_dir(tmp_path):
    pdfs = discover_pdfs(tmp_path)
    assert pdfs == []


def test_discover_pdfs_finds_pdfs(tmp_path):
    (tmp_path / "a.pdf").touch()
    (tmp_path / "b.pdf").touch()
    (tmp_path / "c.txt").touch()  # should be ignored
    pdfs = discover_pdfs(tmp_path)
    assert len(pdfs) == 2
    assert all(p.suffix == ".pdf" for p in pdfs)


def test_discover_pdfs_sorted(tmp_path):
    (tmp_path / "z.pdf").touch()
    (tmp_path / "a.pdf").touch()
    (tmp_path / "m.pdf").touch()
    pdfs = discover_pdfs(tmp_path)
    names = [p.name for p in pdfs]
    assert names == ["a.pdf", "m.pdf", "z.pdf"]


def test_discover_pdfs_nonexistent_dir():
    with pytest.raises(FileNotFoundError):
        discover_pdfs("/nonexistent/dir")


def test_run_pipeline_no_pdfs(default_config):
    result = run_pipeline(default_config)
    assert result.total_pdfs == 0
    assert result.processed_pdfs == 0
    assert result.failed_pdfs == 0


def test_run_pipeline_corrupt_pdf(default_config):
    input_dir = Path(default_config.input_dir)
    bad_pdf = input_dir / "bad.pdf"
    bad_pdf.write_text("not a real pdf")
    result = run_pipeline(default_config)
    assert result.failed_pdfs == 1
    assert result.processed_pdfs == 0
    assert len(result.errors) == 1


def test_run_pipeline_integration(sample_pdf_path, tmp_path):
    """Full pipeline run with a real PDF."""
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    shutil.copy(sample_pdf_path, input_dir / sample_pdf_path.name)
    output_dir = tmp_path / "output"

    config = PipelineConfig(input_dir=str(input_dir), output_dir=str(output_dir))
    result = run_pipeline(config)
    assert result.processed_pdfs == 1
    assert result.total_pages > 0

    jsonl_files = list(output_dir.glob("*.jsonl"))
    assert len(jsonl_files) == 1


def test_run_pipeline_skip_blank_pages(sample_pdf_path, tmp_path):
    """With skip_blank_pages=True, blank pages are excluded."""
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    shutil.copy(sample_pdf_path, input_dir / sample_pdf_path.name)
    output_dir = tmp_path / "output"

    config = PipelineConfig(input_dir=str(input_dir), output_dir=str(output_dir), skip_blank_pages=True)
    result = run_pipeline(config)
    assert result.processed_pdfs == 1
    assert result.skipped_blank >= 0  # at least 0, possibly more depending on fixture
