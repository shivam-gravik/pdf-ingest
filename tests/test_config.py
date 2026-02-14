import pytest

from pdf_ingest.config import PipelineConfig, load_config, merge_cli_overrides
from pdf_ingest.exceptions import ConfigError


def test_load_config_defaults():
    config = load_config(None)
    assert config.input_dir == "./input"
    assert config.output_dir == "./output"
    assert config.ocr.lang == "eng"
    assert config.ocr.psm == 6
    assert config.max_workers == 1


def test_load_config_from_yaml(tmp_path):
    yaml_file = tmp_path / "test.yaml"
    yaml_file.write_text("input_dir: /data\nocr:\n  lang: deu\n")
    config = load_config(str(yaml_file))
    assert config.input_dir == "/data"
    assert config.ocr.lang == "deu"
    # Unspecified fields keep defaults
    assert config.output_dir == "./output"


def test_load_config_missing_file():
    with pytest.raises(ConfigError):
        load_config("/nonexistent/config.yaml")


def test_merge_cli_overrides_flat():
    config = PipelineConfig()
    updated = merge_cli_overrides(config, input_dir="/new/path")
    assert updated.input_dir == "/new/path"
    # Other fields unchanged
    assert updated.output_dir == "./output"


def test_merge_cli_overrides_ocr_nested():
    config = PipelineConfig()
    updated = merge_cli_overrides(config, ocr_lang="deu", ocr_psm=3)
    assert updated.ocr.lang == "deu"
    assert updated.ocr.psm == 3
    # Other OCR fields unchanged
    assert updated.ocr.oem == 3


def test_merge_cli_overrides_ignores_none():
    config = PipelineConfig(input_dir="/original")
    updated = merge_cli_overrides(config, input_dir=None, output_dir=None)
    assert updated.input_dir == "/original"


def test_merge_cli_overrides_no_changes():
    config = PipelineConfig()
    updated = merge_cli_overrides(config)
    assert updated.input_dir == config.input_dir
