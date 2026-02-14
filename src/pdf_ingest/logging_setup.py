import sys

from loguru import logger


def setup_logging(log_level: str = "INFO", log_file: str | None = None) -> None:
    """Configure Loguru for the pipeline. Call once at startup."""
    logger.remove()

    fmt = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> — "
        "<level>{message}</level>"
    )

    logger.add(sys.stderr, level=log_level.upper(), format=fmt, colorize=True)

    if log_file:
        logger.add(log_file, level=log_level.upper(), format=fmt, rotation="10 MB", retention="7 days")
