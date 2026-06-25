import pdfplumber
from pathlib import Path


def extract_text_from_pdf(path: str) -> str:
    """Extract text from PDF file."""
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
    return "\n".join(text_parts)


def extract_text_from_file(path: str) -> str:
    """Extract text from PDF or TXT file based on file extension."""
    file_path = Path(path)
    
    if file_path.suffix.lower() == '.txt':
        # Read as plain text
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    else:
        # Assume PDF
        return extract_text_from_pdf(path)
