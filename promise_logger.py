#!/usr/bin/env python3
"""
AUTHOR: Claude (Anthropic)
FILE: promise_logger.py
PATH: /vertical-ai-autonomous/phase1/promise_logger.py

Harvests promises—commitments you make—from:
- Conversation transcripts (BasicNote)
- Code comments (TODO, FIXME, @needs-refactor, etc.)
- Your explicit statements in the codebase

When you say "we should update zeroclaw", this system hears it,
creates a placeholder, and tracks progress toward fulfillment.

The goal: never let a promise slip through the cracks.
You say it, we remember it, we help you keep it.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict


class PromiseLogger:
    """
    Harvests and tracks promises/commitments from conversations and code.
    """
    
    def __init__(self, workspace_root: Path, config: Dict[str, Any]):
        """
        Initialize promise logger.
        
        Args:
            workspace_root: Root of your workspace
            config: Config dict with paths to BasicNote, etc.
        """
        self.workspace_root = Path(workspace_root)
        self.config = config
        self.state_dir = self.workspace_root / ".autonomous-state"
        self.state_dir.mkdir(exist_ok=True)
        
        self.promise_store = self._load_promises()
        
        # Keywords that signal promises
        self.promise_keywords = {
            "should", "need to", "must", "will", "gonna", "gotta",
            "TODO", "FIXME", "@needs-refactor", "@deprecated",
            "revisit", "finish", "update", "refactor", "improve",
            "integrate", "connect", "bridge", "wire", "implement",
        }
    
    def _load_promises(self) -> Dict[str, Dict[str, Any]]:
        """Load previously logged promises."""
        promise_file = self.state_dir / "promises.json"
        if promise_file.exists():
            try:
                with open(promise_file, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                pass
        return {}
    
    def extract_promises(self) -> List[Dict[str, Any]]:
        """
        Extract promises from all sources.
        
        Returns:
            List of promise objects
        """
        promises = []
        
        # Extract from BasicNote/transcripts
        transcript_promises = self._extract_from_transcripts()
        promises.extend(transcript_promises)
        
        # Extract from code comments
        code_promises = self._extract_from_code_comments()
        promises.extend(code_promises)
        
        # Deduplicate and normalize
        promises = self._deduplicate_promises(promises)
        
        # Save promises
        self._save_promises(promises)
        
        return promises
    
    def _extract_from_transcripts(self) -> List[Dict[str, Any]]:
        """
        Extract promises from BasicNote or transcript files.
        
        [STUB: Requires actual BasicNote path from config]
        """
        promises = []
        
        basicnote_path = self.config.get("basicnote_path")
        if not basicnote_path:
            # Try to find it
            possible_paths = [
                self.workspace_root / ".transcripts",
                self.workspace_root / "transcripts",
                Path.home() / "storage" / "documents" / "BasicNote",
            ]
            for p in possible_paths:
                if p.exists():
                    basicnote_path = p
                    break
        
        if not basicnote_path or not Path(basicnote_path).exists():
            return promises
        
        # Scan transcript files
        for transcript_file in Path(basicnote_path).glob("**/*.txt"):
            try:
                with open(transcript_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                extracted = self._extract_promises_from_text(content, source="transcript")
                promises.extend(extracted)
            
            except Exception as e:
                print(f"Error reading transcript {transcript_file}: {e}")
        
        return promises
    
    def _extract_from_code_comments(self) -> List[Dict[str, Any]]:
        """
        Extract promises from code comments.
        Looks for TODO, FIXME, @needs-refactor, etc.
        """
        promises = []
        
        # Code extensions to scan
        code_extensions = {'.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.kt', '.sh'}
        
        for root, dirs, files in self.workspace_root.rglob('*'):
            # Skip hidden/cache directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            
            for filename in files:
                if Path(filename).suffix in code_extensions:
                    filepath = Path(root) / filename
                    try:
                        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        extracted = self._extract_promise_comments(content, filepath)
                        promises.extend(extracted)
                    
                    except Exception as e:
                        pass
        
        return promises
    
    def _extract_promises_from_text(self, text: str, source: str = "unknown") -> List[Dict[str, Any]]:
        """
        Extract promise statements from free-form text.
        Looks for patterns like "we should X", "need to Y", etc.
        
        [STUB: Could use Ollama for semantic understanding]
        """
        promises = []
        
        # Simple pattern matching for now
        patterns = [
            r"(?:should|need to|must|will|gonna) (?:update|refactor|implement|add|fix|integrate) (\w+)",
            r"(?:TODO|FIXME):\s*(.+?)(?:\n|$)",
            r"@needs-refactor\s+(?:for|to)\s+(.+?)(?:\n|$)",
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                promise_text = match.group(1).strip()
                
                promises.append({
                    "text": promise_text,
                    "source": source,
                    "pattern": pattern,
                    "timestamp": datetime.now().isoformat(),
                    "status": "untracked",
                    "related_terms": self._extract_entities(promise_text),
                })
        
        return promises
    
    def _extract_promise_comments(self, content: str, filepath: Path) -> List[Dict[str, Any]]:
        """
        Extract promise-style comments from code.
        """
        promises = []
        
        # Comment patterns by language
        if filepath.suffix == '.py':
            comment_pattern = r"#\s*(?:TODO|FIXME|BUG|HACK|XXX|STUB|NOTE):\s*(.+?)$"
        elif filepath.suffix in {'.js', '.ts', '.tsx', '.jsx'}:
            comment_pattern = r"//\s*(?:TODO|FIXME|BUG|HACK|XXX|STUB|NOTE):\s*(.+?)$"
        else:
            return promises
        
        matches = re.finditer(comment_pattern, content, re.MULTILINE)
        for match in matches:
            promise_text = match.group(1).strip()
            
            promises.append({
                "text": promise_text,
                "source": "code_comment",
                "filepath": str(filepath.relative_to(self.workspace_root)),
                "timestamp": datetime.now().isoformat(),
                "status": "untracked",
                "type": "code_comment",
                "related_terms": self._extract_entities(promise_text),
            })
        
        return promises
    
    def _extract_entities(self, text: str) -> List[str]:
        """
        Extract key entities/nouns from promise text.
        [STUB: Could use NLP here]
        """
        # Simple approach: split by common separators and filter short words
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'to', 'of', 'in', 'on', 'at', 'is', 'be'}
        entities = [w for w in words if len(w) > 3 and w not in stop_words]
        return list(set(entities))[:5]
    
    def _deduplicate_promises(self, promises: List[Dict]) -> List[Dict]:
        """
        Remove duplicate promises.
        Similar promises are merged.
        """
        seen = {}
        unique_promises = []
        
        for promise in promises:
            # Simple dedup: normalize text and check if we've seen it
            normalized = promise.get("text", "").lower().strip()
            
            if normalized not in seen:
                seen[normalized] = promise
                unique_promises.append(promise)
            else:
                # Merge sources
                if isinstance(seen[normalized].get("source"), str):
                    sources = [seen[normalized]["source"]]
                else:
                    sources = seen[normalized].get("source", [])
                sources.append(promise.get("source"))
                seen[normalized]["source"] = sources
        
        return unique_promises
    
    def _save_promises(self, promises: List[Dict]):
        """Save promises to persistent storage."""
        promise_file = self.state_dir / "promises.json"
        
        # Convert to dict keyed by text for easy lookup
        promise_dict = {}
        for promise in promises:
            key = promise.get("text", "")[:50]  # Use truncated text as key
            promise_dict[key] = promise
        
        with open(promise_file, 'w') as f:
            json.dump(promise_dict, f, indent=2, default=str)
    
    def mark_promise_addressed(self, promise_text: str):
        """Mark a promise as addressed/implemented."""
        promise_file = self.state_dir / "promises.json"
        
        if promise_file.exists():
            with open(promise_file, 'r') as f:
                promises = json.load(f)
            
            # Find and update
            for key, promise in promises.items():
                if promise_text in promise.get("text", ""):
                    promise["status"] = "addressed"
                    promise["addressed_at"] = datetime.now().isoformat()
            
            with open(promise_file, 'w') as f:
                json.dump(promises, f, indent=2, default=str)
    
    def get_pending_promises(self) -> List[Dict[str, Any]]:
        """Get all promises that haven't been addressed yet."""
        promise_file = self.state_dir / "promises.json"
        
        if not promise_file.exists():
            return []
        
        with open(promise_file, 'r') as f:
            promises = json.load(f)
        
        pending = [p for p in promises.values() if p.get("status") != "addressed"]
        return pending


def main():
    """Test the promise logger."""
    workspace = Path.home() / "vertical-ai"
    config = {"basicnote_path": None}
    
    logger = PromiseLogger(workspace, config)
    promises = logger.extract_promises()
    
    print(f"Found {len(promises)} promises")
    for i, promise in enumerate(promises[:5], 1):
        print(f"\n{i}. {promise.get('text')}")
        print(f"   Source: {promise.get('source')}")
        print(f"   Related: {promise.get('related_terms')}")


if __name__ == "__main__":
    main()
