# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import logging
from pathlib import Path

import fitz
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)


class OCRReader:
    def read(self, path: Path) -> str:
        """Read full PDF via OCR."""
        logger.warning(f"Starting full OCR for {path}")
        doc = fitz.open(str(path))
        full_text = []

        for page_num in range(1, len(doc) + 1):
            text = self.read_page(path, page_num)
            full_text.append(f"[PAGE {page_num} (OCR)]\n{text}")

        return "\n".join(full_text)

    def read_page(self, path: Path, page_num: int) -> str:
        """Read a single page via OCR."""
        doc = fitz.open(str(path))
        page = doc.load_page(page_num - 1)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # High res

        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img)

        return text
