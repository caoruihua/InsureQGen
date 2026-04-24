import pytest
from src.pdf_parser import extract_text_from_pdf


def test_extract_text_returns_string():
    pdf_path = "/Users/wengai/Downloads/aitestcase/Annu10734-友邦鑫友相伴青春版2.0年金保险(分红型).pdf"
    text = extract_text_from_pdf(pdf_path)
    assert isinstance(text, str)
    assert len(text) > 0


def test_extract_text_from_nonexistent_raises():
    with pytest.raises(FileNotFoundError):
        extract_text_from_pdf("/nonexistent/file.pdf")
