from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel

from pdf_ingest.exceptions import ConfigError


class OCRConfig(BaseModel):
    lang: str = "eng"
    psm: int = 6
    oem: int = 3
    timeout: int = 30
    min_image_width: int = 50
    min_image_height: int = 50
    preprocess: bool = True


class PipelineConfig(BaseModel):
    input_dir: str = "./input"
    output_dir: str = "./output"
    ocr: OCRConfig = OCRConfig()
    log_level: str = "INFO"
    log_file: Optional[str] = None
    max_workers: int = 1
    skip_blank_pages: bool = False
    image_dpi: int = 200
    extract_tables: bool = True


def load_config(config_path: Optional[str] = None) -> PipelineConfig:
    """Load config from YAML file, with defaults for missing fields."""
    if config_path is None:
        return PipelineConfig()

    path = Path(config_path)
    if not path.exists():
        raise ConfigError(f"Config file not found: {config_path}")

    with open(path) as f:
        data = yaml.safe_load(f) or {}

    return PipelineConfig(**data)


def merge_cli_overrides(config: PipelineConfig, **overrides) -> PipelineConfig:
    """Override config fields from CLI arguments. None values are ignored."""
    updates = {k: v for k, v in overrides.items() if v is not None}

    # Handle nested OCR overrides
    ocr_updates = {}
    for key in list(updates.keys()):
        if key.startswith("ocr_"):
            ocr_field = key[4:]  # strip "ocr_" prefix
            ocr_updates[ocr_field] = updates.pop(key)

    if ocr_updates:
        ocr_data = config.ocr.model_dump()
        ocr_data.update(ocr_updates)
        updates["ocr"] = OCRConfig(**ocr_data)

    if updates:
        config_data = config.model_dump()
        config_data.update(updates)
        return PipelineConfig(**config_data)

    return config
