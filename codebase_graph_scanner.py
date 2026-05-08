#!/usr/bin/env python3
"""
AUTHOR: Claude (Autonomous Agent Protocol)
FILENAME: codebase_graph_scanner.py
PATH: /vertical-ai/systems/codebase_graph_scanner.py
EXTENSION: .py

Codebase Graph Scanner
Maps the structure and dependencies of your entire Code City ecosystem.

Creates a graph where:
- Nodes = files (Python, HTML, JS, shell scripts, etc.)
- Edges = imports, requires, includes, file references

This is the "neural map" - understanding how your codebase thinks about itself.
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class CodebaseGraphScanner:
    """
    Scans a codebase directory and builds a dependency graph.
    
    Understands multiple languages:
    - Python (import, from...import)
    - JavaScript (import, require, <script>)
    - HTML (src, href, <script>)
    - Bash (source, .)
    - JSON (external references)
    """
    
    def __init__(self, root_directory: str):
        self.root = Path(root_directory)
        if not self.root.exists():
            raise ValueError(f"Root directory does not exist: {root_directory}")
        
        self.files_found: Dict[str, dict] = {}
        self.dependencies: List[Tuple[str, str]] = []
        self.import_patterns = self._compile_import_patterns()
        
        logger.info(f"CodebaseGraphScanner initialized for: {self.root}")
    
    def scan(self) -> Dict:
        """
        Execute a full graph scan.
        
        Returns:
            Dictionary containing:
            - files: metadata about each file found
            - dependencies: edges in the dependency graph
            - stats: count summaries
            - graph_structure: adjacency list representation
        """
        self.files_found = {}
        self.dependencies = []
        
        logger.debug(f"Scanning directory tree: {self.root}")
        self._walk_directory()
        
        logger.debug(f"Found {len(self.files_found)} files")
        logger.debug(f"Found {len(self.dependencies)} dependencies")
        
        graph_structure = self._build_adjacency_list()
        
        return {
            'files': self.files_found,
            'dependencies': self.dependencies,
            'stats': {
                'total_files': len(self.files_found),
                'total_dependencies': len(self.dependencies),
                'file_types': self._count_file_types(),
                'scan_timestamp': self._timestamp(),
            },
            'graph_structure': graph_structure,
        }
    
    def _walk_directory(self):
        """
        Recursively walk the directory tree and analyze files.
        """
        for root, dirs, files in os.walk(self.root):
            # Skip hidden and system directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            
            for filename in files:
                filepath = os.path.join(root, filename)
                relative_path = os.path.relpath(filepath, self.root)
                
                # Skip certain files
                if self._should_skip_file(filename):
                    continue
                
                try:
                    self._analyze_file(filepath, relative_path)
                except Exception as e:
                    logger.debug(f"Error analyzing {relative_path}: {e}")
    
    def _should_skip_file(self, filename: str) -> bool:
        """Determine if a file should be skipped in analysis."""
        skip_patterns = [
            '.pyc', '.pyo', '.pyd',  # Python compiled
            '.o', '.a', '.so',        # C compiled
            '.log',                   # Logs
            'node_modules',           # NPM
            '__pycache__',            # Python cache
            '.git',                   # Git
            '.png', '.jpg', '.jpeg', '.gif', '.webp',  # Images
            '.mp4', '.webm',          # Video
            '.zip', '.tar', '.gz',    # Archives
        ]
        
        for pattern in skip_patterns:
            if pattern in filename:
                return True
        
        return False
    
    def _analyze_file(self, filepath: str, relative_path: str):
        """
        Analyze a single file and extract metadata + dependencies.
        """
        try:
            stat = os.stat(filepath)
            size_bytes = stat.st_size
            
            # Store file metadata
            self.files_found[relative_path] = {
                'path': relative_path,
                'full_path': filepath,
                'size_bytes': size_bytes,
                'lines': self._count_lines(filepath) if size_bytes < 1_000_000 else None,
                'type': self._detect_file_type(filepath),
                'last_modified': stat.st_mtime,
                'dependencies': []
            }
            
            # Extract imports/dependencies
            imports = self._extract_dependencies(filepath, relative_path)
            for imported_file in imports:
                self.dependencies.append((relative_path, imported_file))
                self.files_found[relative_path]['dependencies'].append(imported_file)
        
        except Exception as e:
            logger.debug(f"Could not analyze {relative_path}: {e}")
    
    def _extract_dependencies(self, filepath: str, relative_path: str) -> Set[str]:
        """
        Extract all dependencies from a file.
        Handles multiple language/format types.
        """
        imports = set()
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            logger.debug(f"Could not read {relative_path}: {e}")
            return imports
        
        file_type = self._detect_file_type(filepath)
        
        if file_type == 'python':
            imports.update(self._extract_python_imports(content, relative_path))
        elif file_type == 'javascript':
            imports.update(self._extract_js_imports(content, relative_path))
        elif file_type == 'html':
            imports.update(self._extract_html_imports(content, relative_path))
        elif file_type == 'bash':
            imports.update(self._extract_bash_imports(content, relative_path))
        elif file_type == 'json':
            imports.update(self._extract_json_references(content, relative_path))
        
        return imports
    
    def _extract_python_imports(self, content: str, relative_path: str) -> Set[str]:
        """Extract Python import statements."""
        imports = set()
        
        # Match: import module, from module import X
        patterns = [
            r'^import\s+([\w.]+)',
            r'^from\s+([\w.]+)\s+import',
        ]
        
        for line in content.split('\n'):
            line = line.strip()
            if line.startswith('#') or not line:
                continue
            
            for pattern in patterns:
                match = re.match(pattern, line)
                if match:
                    module = match.group(1)
                    # Try to find corresponding file in codebase
                    candidate = module.replace('.', os.sep) + '.py'
                    if candidate in self.files_found or (self.root / candidate).exists():
                        imports.add(candidate)
        
        return imports
    
    def _extract_js_imports(self, content: str, relative_path: str) -> Set[str]:
        """Extract JavaScript import/require statements."""
        imports = set()
        
        patterns = [
            r"import\s+(?:.*?from\s+)?['\"]([^'\"]+)['\"]",
            r"require\s*\(['\"]([^'\"]+)['\"]\)",
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content):
                module = match.group(1)
                # Normalize ./ and ../ relative imports
                if module.startswith('./') or module.startswith('../'):
                    base_dir = os.path.dirname(relative_path)
                    full_path = os.path.normpath(os.path.join(base_dir, module))
                    if not full_path.endswith(('.js', '.jsx', '.ts', '.tsx')):
                        full_path += '.js'
                    if full_path in self.files_found or (self.root / full_path).exists():
                        imports.add(full_path)
        
        return imports
    
    def _extract_html_imports(self, content: str, relative_path: str) -> Set[str]:
        """Extract HTML script/link references."""
        imports = set()
        
        patterns = [
            r'<script\s+src=["\']([^"\']+)["\']',
            r'<link\s+.*?href=["\']([^"\']+)["\']',
            r'<img\s+.*?src=["\']([^"\']+)["\']',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content):
                ref = match.group(1)
                if not ref.startswith(('http://', 'https://', '/')):
                    base_dir = os.path.dirname(relative_path)
                    full_path = os.path.normpath(os.path.join(base_dir, ref))
                    if full_path in self.files_found or (self.root / full_path).exists():
                        imports.add(full_path)
        
        return imports
    
    def _extract_bash_imports(self, content: str, relative_path: str) -> Set[str]:
        """Extract bash source/include statements."""
        imports = set()
        
        patterns = [
            r'source\s+([^\s]+)',
            r'\.\s+([^\s]+)',
        ]
        
        for pattern in patterns:
            for match in re.finditer(pattern, content):
                source_file = match.group(1).strip('\'"')
                base_dir = os.path.dirname(relative_path)
                full_path = os.path.normpath(os.path.join(base_dir, source_file))
                if full_path in self.files_found or (self.root / full_path).exists():
                    imports.add(full_path)
        
        return imports
    
    def _extract_json_references(self, content: str, relative_path: str) -> Set[str]:
        """Extract file references from JSON (especially package.json, configs)."""
        imports = set()
        
        try:
            data = json.loads(content)
            
            # Look for common file reference patterns
            ref_keys = ['main', 'module', 'entry', 'config', 'extends']
            for key in ref_keys:
                if isinstance(data, dict) and key in data:
                    ref = str(data[key])
                    if ref.endswith(('.js', '.json', '.py', '.html')):
                        base_dir = os.path.dirname(relative_path)
                        full_path = os.path.normpath(os.path.join(base_dir, ref))
                        if full_path in self.files_found or (self.root / full_path).exists():
                            imports.add(full_path)
        except json.JSONDecodeError:
            pass
        
        return imports
    
    def _build_adjacency_list(self) -> Dict[str, List[str]]:
        """
        Convert dependency list to adjacency list representation.
        Useful for graph algorithms.
        """
        adjacency = defaultdict(list)
        for source, target in self.dependencies:
            adjacency[source].append(target)
        return dict(adjacency)
    
    def _detect_file_type(self, filepath: str) -> str:
        """Detect file type from extension."""
        ext_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.jsx': 'javascript',
            '.ts': 'javascript',
            '.tsx': 'javascript',
            '.html': 'html',
            '.htm': 'html',
            '.sh': 'bash',
            '.bash': 'bash',
            '.json': 'json',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.txt': 'text',
            '.md': 'markdown',
        }
        
        ext = os.path.splitext(filepath)[1].lower()
        return ext_map.get(ext, 'unknown')
    
    def _count_file_types(self) -> Dict[str, int]:
        """Count files by type."""
        counts = defaultdict(int)
        for file_info in self.files_found.values():
            counts[file_info['type']] += 1
        return dict(counts)
    
    def _count_lines(self, filepath: str) -> Optional[int]:
        """Count lines in a file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for _ in f)
        except Exception:
            return None
    
    def _timestamp(self) -> str:
        """Return current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
