"""Read a PDF document and its corresponding extracted JSON."""

import json
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF


def read_pdf(pdf_path: str | Path) -> list[dict[str, Any]]:

    """Return PDF text page by page, preserving page numbers."""
    
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF file not found: {path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a PDF file, received: {path.name}")

    pages: list[dict[str, Any]] = []
    try:
        with fitz.open(path) as document:
            if document.is_encrypted and not document.authenticate(""):
                raise ValueError(f"PDF is password-protected: {path.name}")

            for page_number, page in enumerate(document, start=1):
                pages.append(
                    {
                        "page": page_number,
                        "text": page.get_text("text").strip(),
                    }
                )
    except fitz.FileDataError as exc:
        raise ValueError(f"Unable to read PDF: {path.name}") from exc

    return pages


def read_json(json_path: str | Path) -> dict[str, Any] | list[Any]:
    """Load and return extracted JSON data."""
    path = Path(json_path)
    if not path.is_file():
        raise FileNotFoundError(f"JSON file not found: {path}")
    if path.suffix.lower() != ".json":
        raise ValueError(f"Expected a JSON file, received: {path.name}")

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in {path.name} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def read_inputs(
    pdf_path: str | Path,
    json_path: str | Path,
) -> tuple[list[dict[str, Any]], dict[str, Any] | list[Any]]:
    """Read both source files and return (PDF pages, extracted JSON)."""
    pdf_pages = read_pdf(pdf_path)
    extracted_data = read_json(json_path)
    return pdf_pages, extracted_data
