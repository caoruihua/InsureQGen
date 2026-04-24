import fitz
from pathlib import Path


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract full text from a text-based PDF."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    doc = fitz.open(pdf_path)
    try:
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        return full_text
    finally:
        doc.close()
