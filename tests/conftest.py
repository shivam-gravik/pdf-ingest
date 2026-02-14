from pathlib import Path

import pytest

from pdf_ingest.config import PipelineConfig


@pytest.fixture
def default_config(tmp_path: Path) -> PipelineConfig:
    """PipelineConfig pointing at tmp_path directories."""
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return PipelineConfig(input_dir=str(input_dir), output_dir=str(output_dir))


@pytest.fixture
def sample_pdf_path() -> Path:
    """Path to the test fixture PDF."""
    p = Path(__file__).parent / "fixtures" / "sample.pdf"
    if not p.exists():
        pytest.skip("sample.pdf fixture not found")
    return p
