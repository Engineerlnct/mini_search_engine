import csv
import io
import re

import openpyxl
from docx import Document
from pypdf import PdfReader


STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "he",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "that",
    "the",
    "to",
    "was",
    "were",
    "will",
    "with",
    "this",
    "but",
    "or",
    "not",
}


def tokenize(text: str) -> list[str]:
    """
    Converts raw text into a list of clean, lowercase tokens
    with punctuation and stop words removed.
    """
    words = re.findall(r"\b[a-z0-9]+\b", text.lower())
    return [word for word in words if word not in STOP_WORDS and len(word) > 1]


def extract_text(filename: str, file_bytes: bytes) -> str:
    """Extracts plain text from TXT, MD, PY, PDF, DOCX, CSV, or XLSX files."""
    ext = filename.lower().split(".")[-1]

    if ext in {"txt", "md", "py"}:
        return file_bytes.decode("utf-8", errors="ignore")

    elif ext == "pdf":
        reader = PdfReader(io.BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    elif ext == "docx":
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join(para.text for para in doc.paragraphs)

    elif ext == "csv":
        text_stream = io.StringIO(file_bytes.decode("utf-8", errors="ignore"))
        reader = csv.reader(text_stream)
        return "\n".join(" ".join(row) for row in reader)

    elif ext == "xlsx":
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
        lines = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                row_text = " ".join(str(cell) for cell in row if cell is not None)
                if row_text.strip():
                    lines.append(row_text)
        return "\n".join(lines)

    return ""
