from __future__ import annotations

from pathlib import Path


def extract_text_from_file(path: Path) -> str:
    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(path)
    if extension == ".txt":
        return path.read_text(encoding="utf-8", errors="ignore")
    if extension in {".docx", ".doc"}:
        return extract_docx_text(path)

    raise ValueError("unsupported file type")


def extract_pdf_text(path: Path) -> str:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PyMuPDF is required for PDF extraction. Install requirements.txt.") from exc

    text_parts = []
    with fitz.open(path) as document:
        for page in document:
            text_parts.append(page.get_text("text"))
    return "\n".join(text_parts)


def extract_docx_text(path: Path) -> str:
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError("python-docx is required for DOCX extraction. Install requirements.txt.") from exc

    if path.suffix.lower() == ".doc":
        raise RuntimeError("Legacy .doc files are not supported. Convert to PDF or DOCX.")

    document = Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs)

