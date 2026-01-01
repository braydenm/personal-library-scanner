import json
import os
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

class SessionManager:
    """Manage saving and loading of scanning sessions"""

    def __init__(self, data_dir: str = "data/sessions"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def save_session(self, processed_books: List[Dict], unprocessed_books: List[Dict],
                     session_name: Optional[str] = None) -> str:
        """
        Save current session to JSON file

        Args:
            processed_books: List of successfully processed books
            unprocessed_books: List of books that couldn't be processed
            session_name: Optional custom name, defaults to timestamp

        Returns:
            Path to saved session file
        """
        if session_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_name = f"session_{timestamp}"

        session_data = {
            "created_at": datetime.now().isoformat(),
            "processed_books": processed_books,
            "unprocessed_books": unprocessed_books,
            "total_books": len(processed_books) + len(unprocessed_books),
            "success_rate": len(processed_books) / (len(processed_books) + len(unprocessed_books)) * 100
                           if (len(processed_books) + len(unprocessed_books)) > 0 else 0
        }

        filename = f"{session_name}.json"
        filepath = self.data_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)

        return str(filepath)

    def load_session(self, filename: str) -> Dict:
        """
        Load a session from JSON file

        Args:
            filename: Name of session file to load

        Returns:
            Dictionary with session data
        """
        filepath = self.data_dir / filename

        if not filepath.exists():
            raise FileNotFoundError(f"Session file not found: {filename}")

        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def list_sessions(self) -> List[Dict]:
        """
        List all available sessions

        Returns:
            List of session info dictionaries
        """
        sessions = []

        for filepath in sorted(self.data_dir.glob("*.json"), reverse=True):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    sessions.append({
                        "filename": filepath.name,
                        "created_at": data.get("created_at", "Unknown"),
                        "total_books": data.get("total_books", 0),
                        "success_rate": data.get("success_rate", 0)
                    })
            except Exception:
                continue

        return sessions

    def delete_session(self, filename: str) -> bool:
        """
        Delete a session file

        Args:
            filename: Name of session file to delete

        Returns:
            True if deleted successfully
        """
        filepath = self.data_dir / filename

        if filepath.exists():
            filepath.unlink()
            return True

        return False
