# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import logging
from pathlib import Path

import fitz  # PyMuPDF

from clauseforge.ingestion.ocr_reader import OCRReader

logger = logging.getLogger(__name__)


class PDFReader:
    def __init__(self) -> None:
        self.ocr_reader = OCRReader()

    def read(self, path: Path) -> str:
        doc = fitz.open(str(path))
        full_text = []

        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()

            # Fallback: if text extraction yields < 100 chars per page, call OCR reader
            if len(text.strip()) < 100:
                logger.warning(f"Low text content on page {page_num}, attempting OCR...")
                # For simplicity in this implementation, if one page needs OCR,
                # we could OCR the whole thing or just that page.
                # Here we'll just use a simple placeholder logic for OCR integration.
                text = self.ocr_reader.read_page(path, page_num)

            full_text.append(f"[PAGE {page_num}]\n{text}")

        return "\n".join(full_text)
