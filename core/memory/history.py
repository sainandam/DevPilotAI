from datetime import datetime
from typing import Any

from config import CACHE_DIR
from utils.file_utils import read_json, write_json


class WorkflowHistory:
    def __init__(self):
        self.path = CACHE_DIR / "workflow_history.json"
        self._history: list[dict] = []
        if self.path.exists():
            data = read_json(self.path)
            self._history = data if isinstance(data, list) else []

    def add(self, entry: dict[str, Any]) -> None:
        entry["timestamp"] = datetime.now().isoformat()
        self._history.insert(0, entry)
        self._history = self._history[:50]
        write_json(self.path, self._history)

    def get_all(self) -> list[dict]:
        return self._history
