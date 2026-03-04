"""Utility functions for handling PDF files."""

from typing import Any
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


def extract_text_from_pdf(f: Any) -> str:
    """Extract all text from a file-like object representing a PDF."""
    if PyPDF2 is None:
        raise RuntimeError("PyPDF2 is required for PDF extraction")
    reader = PyPDF2.PdfReader(f)
    texts = []
    for page in reader.pages:
        texts.append(page.extract_text() or "")
    return "\n".join(texts)
