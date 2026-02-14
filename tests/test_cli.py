from pdf_ingest.cli import build_parser, main


def test_build_parser_defaults():
    parser = build_parser()
    args = parser.parse_args([])
    assert args.input_dir is None
    assert args.config is None
    assert args.ocr_lang is None


def test_build_parser_all_flags():
    parser = build_parser()
    args = parser.parse_args([
        "--input-dir", "/data",
        "--output-dir", "/out",
        "--config", "config.yaml",
        "--log-level", "DEBUG",
        "--max-workers", "4",
        "--skip-blank-pages",
        "--image-dpi", "300",
        "--ocr-lang", "deu",
        "--ocr-psm", "3",
        "--ocr-oem", "1",
        "--ocr-timeout", "60",
    ])
    assert args.input_dir == "/data"
    assert args.output_dir == "/out"
    assert args.log_level == "DEBUG"
    assert args.max_workers == 4
    assert args.skip_blank_pages is True
    assert args.image_dpi == 300
    assert args.ocr_lang == "deu"
    assert args.ocr_psm == 3


def test_main_missing_input_dir(tmp_path):
    code = main(["--input-dir", str(tmp_path / "nonexistent")])
    assert code == 1


def test_main_empty_input(tmp_path):
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    output_dir = tmp_path / "output"
    code = main(["--input-dir", str(input_dir), "--output-dir", str(output_dir)])
    assert code == 0
