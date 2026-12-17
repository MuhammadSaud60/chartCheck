"""Flatten nested JSON into one row per field."""

import json
from pathlib import Path
from typing import Any


def flatten_fields(data: Any) -> list[dict[str, Any]]:

    """Return JSON leaf fields as [{"name": ..., "value": ...}, ...]."""

    fields: list[dict[str, Any]] = []

    def add_field(name: str, value: Any) -> None:
        fields.append({"name": name or "$", "value": value})

    def walk(value: Any, path: str = "") -> None:
        if isinstance(value, dict):
            if not value:
                add_field(path, {})
                return
            for key, child in value.items():
                child_path = f"{path}.{key}" if path else str(key)
                walk(child, child_path)
            return

        if isinstance(value, list):
            if not value:
                add_field(path, [])
                return
            for index, child in enumerate(value):
                walk(child, f"{path}[{index}]")
            return

        add_field(path, value)

    walk(data)
    return fields


def flatten_json_file(json_path: str | Path) -> list[dict[str, Any]]:

    """Load a JSON file and return its fields in flattened form."""
    
    path = Path(json_path)
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    return flatten_fields(data)

