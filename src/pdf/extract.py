from __future__ import annotations

from typing import BinaryIO

import pdfplumber


def extract_text_from_pdf(file_obj: BinaryIO) -> str:
    """
    Extract raw text from all pages of a PDF.

    `file_obj` is expected to be a binary file-like object (e.g. Streamlit UploadedFile).
    """
    texts: list[str] = []
    with pdfplumber.open(file_obj) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                texts.append(page_text)
    return "\n\n".join(texts).strip()
