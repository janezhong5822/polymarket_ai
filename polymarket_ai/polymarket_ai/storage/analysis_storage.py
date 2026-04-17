"""Local JSON storage for AI analysis results"""

import json
import os
from typing import Dict, Any, Optional

from config import Settings


class AnalysisStorage:
    """Manage persisted AI analysis results"""

    def __init__(self, file_path: Optional[str] = None):
        self.file_path = file_path or Settings._resolve_path(Settings.ANALYSIS_STORAGE_FILE)
        self._ensure_directory()

    def _ensure_directory(self) -> None:
        directory = os.path.dirname(self.file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)

    def _load(self) -> Dict[str, Any]:
        if not os.path.exists(self.file_path):
            return {}
        try:
            with open(self.file_path, 'r', encoding='utf-8') as handle:
                return json.load(handle)
        except (json.JSONDecodeError, OSError):
            return {}

    def _save(self, data: Dict[str, Any]) -> None:
        with open(self.file_path, 'w', encoding='utf-8') as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)

    def save_analysis(self, event_id: str, analysis_data: Dict[str, Any]) -> None:
        data = self._load()
        data[event_id] = analysis_data
        self._save(data)

    def get_analysis(self, event_id: str) -> Optional[Dict[str, Any]]:
        return self._load().get(event_id)

    def get_all_analyses(self) -> Dict[str, Any]:
        return self._load()
