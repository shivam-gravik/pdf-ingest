from __future__ import annotations

import argparse
import sys

from pdf_ingest.config import load_config, merge_cli_overrides
from pdf_ingest.logging_setup import setup_logging
from pdf_ingest.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="pdf-ingest",
        description="PDF ingestion and OCR pipeline for RAG systems.",
    )

    parser.add_argument("--input-dir", dest="input_dir", help="Directory containing PDF files to process.")
    parser.add_argument("--output-dir", dest="output_dir", help="Directory for JSONL output files.")
    parser.add_argument("--config", dest="config", help="Path to YAML configuration file.")
    parser.add_argument(
        "--log-level", dest="log_level", choices=["DEBUG", "INFO", "WARNING", "ERROR"], help="Logging level."
    )
    parser.add_argument("--log-file", dest="log_file", help="Path to log file (optional).")
    parser.add_argument("--max-workers", dest="max_workers", type=int, help="Number of parallel workers.")
    parser.add_argument(
        "--skip-blank-pages", dest="skip_blank_pages", action="store_true", default=None,
        help="Skip blank pages in output.",
    )
    parser.add_argument("--image-dpi", dest="image_dpi", type=int, help="DPI for image extraction.")
    parser.add_argument(
        "--no-tables", dest="extract_tables", action="store_false", default=None,
        help="Disable table extraction.",
    )

    ocr_group = parser.add_argument_group("OCR options")
    ocr_group.add_argument("--ocr-lang", dest="ocr_lang", help="Tesseract language(s).")
    ocr_group.add_argument("--ocr-psm", dest="ocr_psm", type=int, help="Tesseract page segmentation mode.")
    ocr_group.add_argument("--ocr-oem", dest="ocr_oem", type=int, help="Tesseract OCR engine mode.")
    ocr_group.add_argument("--ocr-timeout", dest="ocr_timeout", type=int, help="OCR timeout in seconds.")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    # Load base config
    config = load_config(args.config)

    # Merge CLI overrides
    cli_overrides = {
        "input_dir": args.input_dir,
        "output_dir": args.output_dir,
        "log_level": args.log_level,
        "log_file": args.log_file,
        "max_workers": args.max_workers,
        "skip_blank_pages": args.skip_blank_pages,
        "image_dpi": args.image_dpi,
        "ocr_lang": args.ocr_lang,
        "ocr_psm": args.ocr_psm,
        "ocr_oem": args.ocr_oem,
        "ocr_timeout": args.ocr_timeout,
        "extract_tables": args.extract_tables,
    }
    config = merge_cli_overrides(config, **cli_overrides)

    # Setup logging
    setup_logging(log_level=config.log_level, log_file=config.log_file)

    # Run pipeline
    try:
        result = run_pipeline(config)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        return 1

    # Print summary
    print(f"\nDone. {result.processed_pdfs}/{result.total_pdfs} PDFs processed, {result.total_pages} pages written.")
    if result.skipped_blank > 0:
        print(f"  {result.skipped_blank} blank page(s) skipped.")
    if result.failed_pdfs > 0:
        print(f"  {result.failed_pdfs} PDF(s) failed.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
