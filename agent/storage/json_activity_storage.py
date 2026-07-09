import json
from datetime import date
from pathlib import Path
from typing import Any

from agent.storage.activity_storage import ActivityStorage


class JsonActivityStorage(ActivityStorage):
    """Append activity records as JSONL files grouped by date."""

    def __init__(self, base_directory: Path | str = "data/activity") -> None:
        self._base_directory = Path(base_directory)

    def append_record(self, record_date: date, record: dict[str, Any]) -> None:
        self._base_directory.mkdir(parents=True, exist_ok=True)
        file_path = self._base_directory / f"{record_date.isoformat()}.json"
        line = json.dumps(record, ensure_ascii=False)
        with file_path.open("a", encoding="utf-8") as file:
            file.write(f"{line}\n")
