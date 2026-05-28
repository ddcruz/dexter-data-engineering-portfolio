import os
from typing import List
from PyPDF2 import PdfReader
from .config import RAW_DATA_DIR


def list_raw_pdfs() -> List[str]:
    if not os.path.isdir(RAW_DATA_DIR):
        return []

    return [
        os.path.join(RAW_DATA_DIR, f)
        for f in os.listdir(RAW_DATA_DIR)
        if f.lower().endswith(".pdf")
    ]


def pdf_to_text(path: str) -> str:
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n\n".join(pages)
