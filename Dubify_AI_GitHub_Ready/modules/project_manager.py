"""
Project Manager Module - Dubify AI
==================================
Manages project lifecycle, local metadata persistence via JSON,
project directories, and project history retrieval.
"""

import os
import json
import uuid
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


class ProjectManager:
    """Handles local storage and retrieval of dubbing projects."""

    def __init__(self, base_data_dir: Optional[str] = None):
        if base_data_dir is None:
            # Check candidate data directories
            candidates = [
                Path(__file__).resolve().parent.parent / "data",
                Path.cwd() / "data",
                Path.cwd() / "dubify_ai" / "data",
            ]
            self.data_dir = candidates[0]
            for c in candidates:
                if c.exists():
                    self.data_dir = c
                    break
        else:
            self.data_dir = Path(base_data_dir)

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_file = self.data_dir / "projects.json"
        self._ensure_db()

    def _ensure_db(self):
        """Create projects database file if not present."""
        if not self.db_file.exists():
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump({"projects": []}, f, indent=2)

    def _read_db(self) -> Dict[str, Any]:
        """Read all projects from disk."""
        try:
            with open(self.db_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"projects": []}

    def _write_db(self, data: Dict[str, Any]):
        """Write projects to disk."""
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def create_project(
        self,
        name: str,
        original_filename: str,
        source_lang: str = "en",
        target_lang: str = "hi"
    ) -> Dict[str, Any]:
        """Initialize a new dubbing project record."""
        project_id = str(uuid.uuid4())[:8]
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        project = {
            "id": project_id,
            "name": name or f"Project_{project_id}",
            "original_filename": original_filename,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "status": "Created",
            "progress": 0,
            "created_at": now,
            "updated_at": now,
            "duration": 0.0,
            "resolution": "Unknown",
            "file_size_mb": 0.0,
            "segments_count": 0,
            "files": {
                "original_video": None,
                "extracted_audio": None,
                "dubbed_audio": None,
                "final_video": None,
                "transcript_json": None,
                "srt_file": None,
            },
            "segments": []
        }

        db = self._read_db()
        db["projects"].insert(0, project)
        self._write_db(db)
        return project

    def update_project(self, project_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update existing project record."""
        db = self._read_db()
        updated_proj = None
        for proj in db.get("projects", []):
            if proj["id"] == project_id:
                proj.update(updates)
                proj["updated_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                updated_proj = proj
                break

        if updated_proj:
            self._write_db(db)
        return updated_proj

    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Fetch project by ID."""
        db = self._read_db()
        for proj in db.get("projects", []):
            if proj["id"] == project_id:
                return proj
        return None

    def list_projects(self) -> List[Dict[str, Any]]:
        """Return list of all projects sorted newest first."""
        db = self._read_db()
        return db.get("projects", [])

    def delete_project(self, project_id: str) -> bool:
        """Delete project metadata and associated temporary files."""
        db = self._read_db()
        projects = db.get("projects", [])
        initial_len = len(projects)
        target = next((p for p in projects if p["id"] == project_id), None)

        if target:
            # Clean up generated files if safe
            for file_path in target.get("files", {}).values():
                if file_path and os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass

        db["projects"] = [p for p in projects if p["id"] != project_id]
        if len(db["projects"]) < initial_len:
            self._write_db(db)
            return True
        return False

    def get_stats(self) -> Dict[str, Any]:
        """Calculate dashboard statistics."""
        projects = self.list_projects()
        total = len(projects)
        completed = sum(1 for p in projects if p.get("status") == "Completed")
        processing = sum(1 for p in projects if p.get("status") in ["Processing", "Transcribing", "Translating", "Dubbing"])
        total_duration = sum(p.get("duration", 0.0) for p in projects)

        return {
            "total_projects": total,
            "completed_projects": completed,
            "processing_projects": processing,
            "total_dubbed_seconds": round(total_duration, 1),
        }
