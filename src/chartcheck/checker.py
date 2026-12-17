"""Check whether flattened JSON field values appear in PDF text."""

import re
from typing import Any


def _normalise_text(text: str) -> str:

    """Collapse whitespace while preserving the original words and punctuation."""

    return " ".join(text.split())


def _exact_value_pattern(value: str) -> re.Pattern[str]:

    """Build a case-insensitive pattern for an exact value, allowing PDF line breaks."""

    parts = value.split()
    escaped_value = r"\s+".join(re.escape(part) for part in parts)

    # Avoid matching a value such as 5 inside 150, or 10 inside 100.
    left_boundary = r"(?<!\w)" if value[0].isalnum() or value[0] == "_" else ""
    right_boundary = r"(?!\w)" if value[-1].isalnum() or value[-1] == "_" else ""

    return re.compile(left_boundary + escaped_value + right_boundary, re.IGNORECASE)


def check_value(value: Any, pages: list[dict[str, Any]]) -> dict[str, Any]:

    """Check one field value against PDF pages using exact text matching."""

    if value is None or isinstance(value, (dict, list)):
        return {
            "status": "not_checkable",
            "found": False,
            "matching_pages": [],
        }

    value_text = _normalise_text(str(value))
    if not value_text:
        return {
            "status": "not_checkable",
            "found": False,
            "matching_pages": [],
        }

    pattern = _exact_value_pattern(value_text)
    matching_pages: list[int] = []

    for page_data in pages:
        page_number = page_data.get("page")
        page_text = page_data.get("text", "")
        if not isinstance(page_text, str):
            continue

        searchable_text = _normalise_text(page_text)
        if pattern.search(searchable_text):
            matching_pages.append(page_number)

    return {
        "status": "found" if matching_pages else "not_found",
        "found": bool(matching_pages),
        "matching_pages": matching_pages,
    }


def check_fields(
    fields: list[dict[str, Any]],
    pages: list[dict[str, Any]], ) -> list[dict[str, Any]]:

    """Check every flattened field and return its value-match result."""
    
    results: list[dict[str, Any]] = []

    for field in fields:
        name = field.get("name", "")
        value = field.get("value")
        match = check_value(value, pages)

        results.append(
            {
                "name": name,
                "value": value,
                **match,
            }
        )

    return results
