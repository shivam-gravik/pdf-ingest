from pathlib import Path
from typing import Generator

import fitz  # PyMuPDF

from pdf_ingest.exceptions import CorruptPDFError


class PDFReader:
    """Opens a PDF and provides page-level access to text and raw image data."""

    def __init__(self, pdf_path: str | Path):
        self.pdf_path = Path(pdf_path)
        try:
            self.doc = fitz.open(str(self.pdf_path))
        except Exception as e:
            raise CorruptPDFError(f"Cannot open PDF: {self.pdf_path} — {e}") from e

    @property
    def page_count(self) -> int:
        return len(self.doc)

    @property
    def pdf_metadata(self) -> dict:
        return self.doc.metadata or {}

    def iter_pages(self) -> Generator[fitz.Page, None, None]:
        for page in self.doc:
            yield page

    def get_page_text(self, page: fitz.Page) -> str:
        """Extract text from the text layer. Returns empty string if none."""
        return page.get_text("text").strip()

    def get_page_images(self, page: fitz.Page) -> list[dict]:
        """
        Extract embedded images from a page.

        Returns list of dicts:
          - xref: int
          - bbox: [x0, y0, x1, y1]
          - width: int
          - height: int
          - image_bytes: bytes
          - ext: str (e.g. "png", "jpeg")
        """
        images = []
        image_list = page.get_images(full=True)

        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]
            try:
                base_image = self.doc.extract_image(xref)
                if base_image is None:
                    continue

                # Get image bounding box from the page
                bbox = self._get_image_bbox(page, img_info)

                images.append({
                    "xref": xref,
                    "bbox": bbox,
                    "width": base_image["width"],
                    "height": base_image["height"],
                    "image_bytes": base_image["image"],
                    "ext": base_image["ext"],
                })
            except Exception:
                # Skip images that can't be extracted
                continue

        return images

    def _get_image_bbox(self, page: fitz.Page, img_info: tuple) -> list[float]:
        """Get bounding box for an image on the page."""
        xref = img_info[0]
        try:
            rects = page.get_image_rects(xref)
            if rects:
                r = rects[0]
                return [r.x0, r.y0, r.x1, r.y1]
        except Exception:
            pass
        return [0.0, 0.0, 0.0, 0.0]

    def get_page_tables(self, page: fitz.Page) -> list[dict]:
        """Extract tables from a page using PyMuPDF's find_tables().

        Returns list of dicts with table_index, bbox, row_count, col_count,
        cells (2D list), header (list), and markdown (str).
        """
        tables = []
        try:
            table_finder = page.find_tables()
            for idx, table in enumerate(table_finder.tables):
                raw_cells = table.extract()
                clean_cells = [
                    [cell if cell is not None else "" for cell in row]
                    for row in raw_cells
                ]

                header_names = []
                if table.header and table.header.names:
                    header_names = [name if name is not None else "" for name in table.header.names]

                tables.append({
                    "table_index": idx,
                    "bbox": list(table.bbox),
                    "row_count": table.row_count,
                    "col_count": table.col_count,
                    "cells": clean_cells,
                    "header": header_names,
                    "markdown": table.to_markdown(),
                })
        except Exception:
            pass

        return tables

    def close(self):
        if self.doc:
            self.doc.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
