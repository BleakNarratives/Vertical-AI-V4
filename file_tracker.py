#!/usr/bin/env python3
"""
AUTHOR: Claude (Anthropic)
FILE: file_tracker.py
PATH: /vertical-ai-autonomous/phase1/file_tracker.py

Maintains semantic fingerprints of files so we can track them even 
when they move or get renamed. This is the resilience layer—files 
disappear, but we remember what they are and hunt them down.

Each file gets:
- Content hash (SHA256)
- Semantic signature (key functions, classes, imports)
- Metadata (size, line count, modification time)
"""

import json
import hashlib
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import difflib


class FileTracker:
    """
    Tracks files by their semantic fingerprint, not just path.
    If a file moves, we'll find it.
    """
    
    def __init__(self, state_dir: Path):
        """
        Initialize file tracker.
        
        Args:
            state_dir: Directory to store tracking data
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(exist_ok=True)
        
        self.tracking_file = self.state_dir / "file_tracking.json"
        self.tracked_files = self._load_tracking_data()
    
    def _load_tracking_data(self) -> Dict[str, Dict[str, Any]]:
        """Load previously tracked files."""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                pass
        return {}
    
    def _compute_hash(self, filepath: Path) -> str:
        """Compute SHA256 hash of file content."""
        sha256 = hashlib.sha256()
        try:
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    sha256.update(chunk)
            return sha256.hexdigest()
        except IOError:
            return ""
    
    def _extract_semantic_signature(self, filepath: Path) -> Dict[str, Any]:
        """
        Extract semantic signature (function names, classes, key imports).
        This signature identifies what a file IS, not where it is.
        """
        signature = {
            "functions": [],
            "classes": [],
            "key_imports": [],
            "line_count": 0,
            "size_bytes": 0,
        }
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            signature["line_count"] = len(content.split('\n'))
            signature["size_bytes"] = len(content.encode('utf-8'))
            
            # Extract key identifiers (very simple approach)
            # For Python files
            if filepath.suffix == '.py':
                # Find function definitions
                import re
                func_pattern = r"^def\s+(\w+)"
                signature["functions"] = re.findall(func_pattern, content, re.MULTILINE)
                
                # Find class definitions
                class_pattern = r"^class\s+(\w+)"
                signature["classes"] = re.findall(class_pattern, content, re.MULTILINE)
                
                # Find key imports (first few)
                import_pattern = r"^(?:from|import)\s+([^\s]+)"
                imports = re.findall(import_pattern, content, re.MULTILINE)
                signature["key_imports"] = imports[:5]
            
            # For JS/TS files
            elif filepath.suffix in {'.js', '.ts', '.tsx', '.jsx'}:
                import re
                func_pattern = r"(?:function|const|let)\s+(\w+)"
                signature["functions"] = re.findall(func_pattern, content)[:10]
                
                class_pattern = r"class\s+(\w+)"
                signature["classes"] = re.findall(class_pattern, content)
                
                import_pattern = r"import\s+.*?\s+from\s+['\"]([^'\"]+)['\"]"
                signature["key_imports"] = re.findall(import_pattern, content)[:5]
        
        except Exception as e:
            signature["error"] = str(e)
        
        return signature
    
    def track_file(self, filepath: Path, label: Optional[str] = None) -> str:
        """
        Track a file with its semantic signature.
        
        Args:
            filepath: Path to the file
            label: Optional human-readable label
            
        Returns:
            File ID (unique identifier)
        """
        file_hash = self._compute_hash(filepath)
        signature = self._extract_semantic_signature(filepath)
        
        # Generate unique ID from hash
        file_id = file_hash[:16]
        
        # Store tracking data
        self.tracked_files[file_id] = {
            "last_seen_path": str(filepath),
            "last_seen_time": datetime.now().isoformat(),
            "content_hash": file_hash,
            "semantic_signature": signature,
            "label": label,
            "moved_count": 0,
        }
        
        self._save_tracking_data()
        return file_id
    
    def find_file(self, file_id: str, search_root: Path) -> Optional[Path]:
        """
        Find a tracked file by its ID (semantic fingerprint).
        Even if it moved, we'll find it.
        
        Args:
            file_id: File ID from tracking
            search_root: Root directory to search in
            
        Returns:
            Path to the file if found, None otherwise
        """
        if file_id not in self.tracked_files:
            return None
        
        tracked = self.tracked_files[file_id]
        last_known = Path(tracked["last_seen_path"])
        
        # First, try the last known location
        if last_known.exists():
            if self._compute_hash(last_known) == tracked["content_hash"]:
                return last_known
        
        # Search by content hash
        for root, dirs, files in os.walk(search_root):
            for filename in files:
                filepath = Path(root) / filename
                if self._compute_hash(filepath) == tracked["content_hash"]:
                    # Found it! Update tracking
                    tracked["last_seen_path"] = str(filepath)
                    tracked["moved_count"] = tracked.get("moved_count", 0) + 1
                    tracked["last_seen_time"] = datetime.now().isoformat()
                    self._save_tracking_data()
                    return filepath
        
        # Last resort: search by semantic signature similarity
        # [STUB: Would use fuzzy matching on signature - deferred for performance]
        
        return None
    
    def detect_changes(self, current_graph: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Compare current codebase state with last known state.
        
        Returns:
            Dict with 'added', 'removed', 'modified', 'moved' files
        """
        changes = {
            "added": [],
            "removed": [],
            "modified": [],
            "moved": [],
        }
        
        current_files = set(current_graph.get("files", {}).keys())
        previous_files = set(self.tracked_files.keys())
        
        # Find added files (in current, not in tracked)
        for filepath in current_files:
            found = False
            for tracked_id, tracked_info in self.tracked_files.items():
                if tracked_info["last_seen_path"] == filepath:
                    found = True
                    break
            
            if not found:
                changes["added"].append(filepath)
        
        # Find removed files (in tracked, not in current)
        # [STUB: Would check if files still exist or have been deleted]
        
        # Find modified files (same path, different content)
        for filepath, file_info in current_graph.get("files", {}).items():
            for tracked_id, tracked_info in self.tracked_files.items():
                if tracked_info["last_seen_path"] == filepath:
                    if tracked_info["content_hash"] != file_info.get("content_hash"):
                        changes["modified"].append(filepath)
        
        return changes
    
    def _save_tracking_data(self):
        """Persist tracking data to disk."""
        with open(self.tracking_file, 'w') as f:
            json.dump(self.tracked_files, f, indent=2)
    
    def get_file_provenance(self, file_id: str) -> Dict[str, Any]:
        """
        Get the full history/provenance of a tracked file.
        """
        if file_id not in self.tracked_files:
            return {}
        
        tracked = self.tracked_files[file_id]
        return {
            "file_id": file_id,
            "current_location": tracked["last_seen_path"],
            "times_moved": tracked.get("moved_count", 0),
            "last_seen": tracked["last_seen_time"],
            "semantic_signature": tracked["semantic_signature"],
            "label": tracked.get("label"),
        }
    
    def get_all_tracked_files(self) -> Dict[str, Dict[str, Any]]:
        """Get info on all tracked files."""
        result = {}
        for file_id, info in self.tracked_files.items():
            result[file_id] = {
                "label": info.get("label"),
                "current_path": info["last_seen_path"],
                "last_seen": info["last_seen_time"],
                "moved_count": info.get("moved_count", 0),
            }
        return result


def main():
    """Test the file tracker."""
    import tempfile
    
    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = FileTracker(state_dir)
        
        # Create a test file
        test_file = Path(tmpdir) / "test.py"
        test_file.write_text("def hello():\n    print('world')\n")
        
        # Track it
        file_id = tracker.track_file(test_file, label="test_function")
        print(f"Tracked file with ID: {file_id}")
        
        # Simulate moving the file
        new_location = Path(tmpdir) / "subdir" / "test.py"
        new_location.parent.mkdir(exist_ok=True)
        test_file.rename(new_location)
        
        # Try to find it
        found = tracker.find_file(file_id, Path(tmpdir))
        print(f"Found moved file at: {found}")
        
        # Get provenance
        provenance = tracker.get_file_provenance(file_id)
        print(f"File provenance: {json.dumps(provenance, indent=2)}")


if __name__ == "__main__":
    main()
