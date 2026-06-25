import types
import pytest


def test_extract_text_from_pdf_monkeypatch(monkeypatch):
    # create a fake pdfplumber module behavior
    fake_pages = [types.SimpleNamespace(extract_text=lambda: "Page 1 text"),
                  types.SimpleNamespace(extract_text=lambda: "Page 2 text")]

    class FakePDF:
        def __init__(self, path):
            self.pages = fake_pages

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    def fake_open(path):
        return FakePDF(path)

    monkeypatch.setattr("pdfplumber.open", fake_open)

    # import the function under test
    from ..services.pdf_parser import extract_text_from_pdf

    text = extract_text_from_pdf("dummy.pdf")
    assert "Page 1 text" in text
    assert "Page 2 text" in text
