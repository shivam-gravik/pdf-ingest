import io

from PIL import Image


class ImageExtractor:
    """Converts raw image bytes from PyMuPDF into PIL Images for OCR."""

    @staticmethod
    def bytes_to_pil(image_bytes: bytes, ext: str) -> Image.Image:
        """Convert raw bytes to PIL Image."""
        return Image.open(io.BytesIO(image_bytes))

    @staticmethod
    def extract_from_page(
        pdf_reader, page, min_width: int = 50, min_height: int = 50
    ) -> list[dict]:
        """
        Get all images from a page via PDFReader, convert to PIL.

        Returns list of dicts with:
          - pil_image: PIL.Image.Image
          - bbox: [x0, y0, x1, y1]
          - width: int
          - height: int
          - index: int
        """
        raw_images = pdf_reader.get_page_images(page)
        results = []

        for idx, raw in enumerate(raw_images):
            if raw["width"] < min_width or raw["height"] < min_height:
                continue

            try:
                pil_image = ImageExtractor.bytes_to_pil(
                    raw["image_bytes"], raw["ext"]
                )
                results.append({
                    "pil_image": pil_image,
                    "bbox": raw["bbox"],
                    "width": raw["width"],
                    "height": raw["height"],
                    "index": idx,
                })
            except Exception:
                continue

        return results
