"""Run exact field matching for all ten note and extracted JSON pairs."""

from pathlib import Path

from chartcheck.auditor import read_json
from chartcheck.checker import check_fields
from chartcheck.fields import flatten_fields


PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTES_DIR = PROJECT_ROOT / "data" / "notes"
JSON_DIR = PROJECT_ROOT / "data" / "wrong"


def test_all_ten_notes_against_json_files() -> None:
    for number in range(1, 11):
        note_path = NOTES_DIR / f"note-{number:02}.txt"
        json_path = JSON_DIR / f"note-{number:02}.json"

        assert note_path.is_file(), f"Source note not found: {note_path}"
        assert json_path.is_file(), f"Extracted JSON not found: {json_path}"

        note_text = note_path.read_text(encoding="utf-8").strip()
        assert note_text, f"Source note is empty: {note_path}"

        fields = flatten_fields(read_json(json_path))
        pages = [{"page": 1, "text": note_text}]
        results = check_fields(fields, pages)

        found = sum(item["status"] == "found" for item in results)
        not_found = sum(item["status"] == "not_found" for item in results)
        not_checkable = sum(item["status"] == "not_checkable" for item in results)

        print(f"\nExact-match results: {note_path.name}")
        print(f"Total: {len(results)} | Found: {found} | Not found: {not_found} | Not checkable: {not_checkable}")
        for item in results:
            print(f'{item["status"].upper():14} {item["name"]}: {item["value"]!r}')

        assert len(results) == found + not_found + not_checkable
