import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set


class DirectoryHistory:
    """Track directory state over time to detect added/deleted/moved files."""

    def __init__(self, data_file: Path = None):
        if data_file is None:
            data_file = Path.home() / ".smart_file_organizer_history.json"
        self.data_file = data_file
        self.history: Dict[str, List[Dict]] = self._load()

    def _load(self) -> Dict:
        """Load history from file."""
        if self.data_file.exists():
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}

    def _save(self):
        """Save history to file."""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2)
        except IOError as e:
            print(f"Error saving history: {e}")

    def get_previous_state(self, folder_path: str) -> Set[str]:
        """Get the set of files from the last recorded state of a folder."""
        folder_key = str(Path(folder_path).resolve())
        if folder_key in self.history and self.history[folder_key]:
            return set(self.history[folder_key][-1]["files"])
        return set()

    def record_state(self, folder_path: str, files: List[str]):
        """Record the current state of a folder."""
        folder_key = str(Path(folder_path).resolve())
        if folder_key not in self.history:
            self.history[folder_key] = []

        self.history[folder_key].append({
            "timestamp": datetime.now().isoformat(),
            "files": files
        })

        # Keep only last 50 states per folder
        if len(self.history[folder_key]) > 50:
            self.history[folder_key] = self.history[folder_key][-50:]

        self._save()

    def get_changes(self, folder_path: str, current_files: List[str]) -> Dict:
        """
        Compare current files with previous state and return changes.
        Returns: {"added": [...], "deleted": [...], "unchanged": [...]}
        """
        previous_files = self.get_previous_state(folder_path)
        current_set = set(current_files)

        added = sorted(current_set - previous_files)
        deleted = sorted(previous_files - current_set)
        unchanged = sorted(current_set & previous_files)

        return {
            "added": added,
            "deleted": deleted,
            "unchanged": unchanged
        }


# Global instance
directory_history = DirectoryHistory()