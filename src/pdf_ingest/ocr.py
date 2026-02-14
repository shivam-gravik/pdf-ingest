from PIL import Image, ImageFilter
import pytesseract
from pytesseract import Output
from loguru import logger

from pdf_ingest.config import OCRConfig


class OCREngine:
    """Tesseract OCR wrapper with preprocessing."""

    def __init__(self, config: OCRConfig):
        self.config = config

    def extract_text(self, image: Image.Image) -> tuple[str, float | None]:
        """
        Run OCR on a PIL Image.
        Returns (extracted_text, confidence_score).
        Confidence is average word confidence, or None on failure.
        """
        try:
            if self.config.preprocess:
                image = self.preprocess_image(image)

            custom_config = f"--psm {self.config.psm} --oem {self.config.oem}"
            data = pytesseract.image_to_data(
                image,
                lang=self.config.lang,
                config=custom_config,
                timeout=self.config.timeout,
                output_type=Output.DICT,
            )

            # Extract words and their confidences
            words = []
            confidences = []
            for i, text in enumerate(data["text"]):
                text = text.strip()
                if text:
                    words.append(text)
                    conf = data["conf"][i]
                    if isinstance(conf, (int, float)) and conf >= 0:
                        confidences.append(float(conf))

            extracted_text = " ".join(words)
            avg_confidence = (
                round(sum(confidences) / len(confidences) / 100, 2)
                if confidences
                else None
            )

            return extracted_text, avg_confidence

        except Exception as e:
            logger.warning("OCR extraction failed: {}", e)
            return "", None

    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Grayscale, sharpen, and threshold for better OCR accuracy."""
        # Convert to grayscale
        image = image.convert("L")
        # Sharpen to improve text edges
        image = image.filter(ImageFilter.SHARPEN)
        # Apply binary threshold (Otsu-like: use 128 as midpoint)
        image = image.point(lambda x: 255 if x > 128 else 0, mode="1")
        return image

    def is_valid_size(self, width: int, height: int) -> bool:
        return (
            width >= self.config.min_image_width
            and height >= self.config.min_image_height
        )
