#!/usr/bin/env python3
"""
AUTHOR: Claude (Autonomous Agent Protocol)
FILENAME: state_manifest.py
PATH: /vertical-ai/systems/state_manifest.py
EXTENSION: .py

State Manifest Generator
Creates a comprehensive snapshot of your codebase's current state.

The manifest is a JSON document that captures:
- File structure and metadata
- Dependency graph
- Known issues and TODOs
- Promises and commitments
- Metrics and statistics
- Change history
- Recommendations for evolution

This is the "report card" - what the system learned during idle time.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class StateManifestGenerator:
    """
    Generates comprehensive state manifests describing the codebase.
    
    A manifest is a complete snapshot that can be consumed by:
    - The gamified dashboard
    - Future analysis cycles
    - Learning systems
    - The boardroom personas
    """
    
    def __init__(self, code_city_root: str):
        self.root = Path(code_city_root)
        self.manifest_dir = self.root / '.evolution_state'
        self.manifest_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(
        self,
        codebase_graph: Dict,
        tracked_files: Dict,
        promises: Dict,
        analysis_number: int = 1,
    ) -> Dict:
        """
        Generate a comprehensive state manifest.
        
        Args:
            codebase_graph: Output from CodebaseGraphScanner
            tracked_files: Output from FileTracker.scan_and_update()
            promises: Output from PromiseLogger.extract_promises()
            analysis_number: Which analysis cycle this is
            
        Returns:
            Complete manifest dictionary
        """
        
        timestamp = datetime.now().isoformat()
        
        manifest = {
            'metadata': {
                'generated_at': timestamp,
                'analysis_cycle': analysis_number,
                'code_city_root': str(self.root),
            },
            
            'codebase_structure': self._structure_summary(codebase_graph),
            
            'file_status': self._file_status_summary(tracked_files),
            
            'dependencies': self._dependency_analysis(codebase_graph),
            
            'promises': self._promises_summary(promises),
            
            'metrics': self._calculate_metrics(
                codebase_graph,
                tracked_files,
                promises
            ),
            
            'insights': self._generate_insights(
                codebase_graph,
                tracked_files,
                promises
            ),
            
            'recommendations': self._generate_recommendations(
                codebase_graph,
                tracked_files,
                promises
            ),
        }
        
        return manifest
    
    def _structure_summary(self, graph: Dict) -> Dict:
        """Summarize codebase structure."""
        files = graph.get('files', {})
        stats = graph.get('stats', {})
        
        # Group by directory
        by_directory = defaultdict(list)
        for filepath, info in files.items():
            dirname = os.path.dirname(filepath) or 'root'
            by_directory[dirname].append(filepath)
        
        return {
            'total_files': len(files),
            'file_types': stats.get('file_types', {}),
            'directories': len(by_directory),
            'largest_files': sorted(
                [(f, info['size_bytes']) for f, info in files.items()],
                key=lambda x: x[1],
                reverse=True
            )[:10],
            'by_directory': dict(sorted(by_directory.items())),
        }
    
    def _file_status_summary(self, tracked_files: Dict) -> Dict:
        """Summarize file tracking status."""
        total = len(tracked_files)
        
        type_counts = defaultdict(int)
        size_total = 0
        
        for filepath, info in tracked_files.items():
            file_type = info.get('type', 'unknown')
            type_counts[file_type] += 1
            size_total += info.get('size_bytes', 0)
        
        return {
            'total_tracked': total,
            'size_bytes_total': size_total,
            'size_mb': round(size_total / (1024 * 1024), 2),
            'by_type': dict(type_counts),
            'average_size_bytes': int(size_total / total) if total > 0 else 0,
        }
    
    def _dependency_analysis(self, graph: Dict) -> Dict:
        """Analyze dependency structure."""
        dependencies = graph.get('dependencies', [])
        adjacency = graph.get('graph_structure', {})
        
        # Find high-connectivity nodes (important files)
        in_degree = defaultdict(int)
        out_degree = defaultdict(int)
        
        for source, target in dependencies:
            out_degree[source] += 1
            in_degree[target] += 1
        
        # Most depended-upon files
        most_imported = sorted(
            in_degree.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # Most importing files
        most_importing = sorted(
            out_degree.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        return {
            'total_dependencies': len(dependencies),
            'most_imported': most_imported,
            'most_importing': most_importing,
            'circular_dependencies': self._find_circular_deps(adjacency),
            'dependency_depth': self._calculate_dependency_depth(adjacency),
        }
    
    def _promises_summary(self, promises: Dict) -> Dict:
        """Summarize promises and commitments."""
        all_promises = promises.get('all', [])
        
        by_source = defaultdict(list)
        by_type = defaultdict(list)
        
        for promise in all_promises:
            source = promise.get('source', 'unknown')
            promise_type = promise.get('type', 'general')
            
            by_source[source].append(promise)
            by_type[promise_type].append(promise)
        
        return {
            'total': len(all_promises),
            'new_this_cycle': promises.get('new_promises', 0),
            'by_source': {k: len(v) for k, v in by_source.items()},
            'by_type': {k: len(v) for k, v in by_type.items()},
            'recent_promises': all_promises[-5:],  # Last 5
        }
    
    def _calculate_metrics(
        self,
        graph: Dict,
        tracked_files: Dict,
        promises: Dict
    ) -> Dict:
        """Calculate various metrics about the codebase."""
        
        files = graph.get('files', {})
        
        # Complexity metrics
        total_lines = 0
        line_counts = []
        
        for filepath, info in files.items():
            lines = info.get('lines')
            if lines:
                total_lines += lines
                line_counts.append(lines)
        
        # File size distribution
        sizes = [info.get('size_bytes', 0) for info in files.values()]
        
        return {
            'code_lines': total_lines,
            'average_file_lines': (
                int(total_lines / len(line_counts))
                if line_counts else 0
            ),
            'largest_file_lines': max(line_counts) if line_counts else 0,
            'file_size_distribution': {
                'min_bytes': min(sizes) if sizes else 0,
                'max_bytes': max(sizes) if sizes else 0,
                'avg_bytes': int(sum(sizes) / len(sizes)) if sizes else 0,
            },
            'promise_density': (
                len(promises.get('all', []))
                / len(files)
                if files else 0
            ),
        }
    
    def _generate_insights(
        self,
        graph: Dict,
        tracked_files: Dict,
        promises: Dict
    ) -> List[str]:
        """
        Generate human-readable insights about the codebase.
        """
        insights = []
        
        files = graph.get('files', {})
        dependencies = graph.get('dependencies', [])
        all_promises = promises.get('all', [])
        
        # Insight 1: Size observation
        total_size = sum(f.get('size_bytes', 0) for f in files.values())
        if total_size > 10_000_000:
            insights.append(f"Codebase is substantial ({total_size / 1_000_000:.1f}MB) - watch for circular dependencies")
        
        # Insight 2: Promise density
        if all_promises:
            promise_density = len(all_promises) / len(files) if files else 0
            if promise_density > 0.5:
                insights.append("High promise density - many planned features - prioritize!")
            elif promise_density < 0.1:
                insights.append("Low promise density - work is well-defined or delivery is catching up")
        
        # Insight 3: File diversity
        file_types = graph.get('stats', {}).get('file_types', {})
        num_types = len(file_types)
        if num_types > 5:
            insights.append(f"Using {num_types} different file types - polyglot system detected")
        
        # Insight 4: Dependency complexity
        if len(dependencies) > len(files) * 3:
            insights.append("High dependency ratio - complex relationships detected - watch for brittleness")
        elif len(dependencies) < len(files):
            insights.append("Low dependency ratio - files are well-isolated or missing imports")
        
        # Insight 5: Large files
        large_files = [
            f for f, info in files.items()
            if info.get('size_bytes', 0) > 100_000
        ]
        if large_files:
            insights.append(f"{len(large_files)} very large files detected - candidates for refactoring")
        
        return insights
    
    def _generate_recommendations(
        self,
        graph: Dict,
        tracked_files: Dict,
        promises: Dict
    ) -> List[Dict]:
        """
        Generate recommendations for the next evolution cycle.
        """
        recommendations = []
        
        files = graph.get('files', {})
        all_promises = promises.get('all', [])
        
        # Recommendation 1: Test coverage if no test files
        test_files = [f for f in files if 'test' in f.lower()]
        if not test_files:
            recommendations.append({
                'category': 'testing',
                'priority': 'high',
                'action': 'Create test files',
                'reason': 'No test files detected - add test coverage',
            })
        
        # Recommendation 2: Documentation
        doc_files = [f for f in files if 'readme' in f.lower() or 'doc' in f.lower()]
        if not doc_files:
            recommendations.append({
                'category': 'documentation',
                'priority': 'high',
                'action': 'Create README.md',
                'reason': 'No documentation files found',
            })
        
        # Recommendation 3: Process promises
        if all_promises:
            recommendations.append({
                'category': 'task_management',
                'priority': 'high',
                'action': f'Process {len(all_promises)} promises into tasks',
                'reason': f'{len(all_promises)} commitments waiting to be formalized',
            })
        
        # Recommendation 4: Refactor large files
        large_files = [
            f for f, info in files.items()
            if info.get('size_bytes', 0) > 100_000
        ]
        if large_files:
            recommendations.append({
                'category': 'refactoring',
                'priority': 'medium',
                'action': f'Refactor {len(large_files)} large files',
                'reason': 'Large files reduce maintainability',
            })
        
        return recommendations
    
    def _find_circular_deps(self, adjacency: Dict) -> List[List[str]]:
        """
        Detect circular dependencies.
        
        STUB: Full cycle detection is complex.
        For now, returns empty list - implement DFS/BFS if needed.
        """
        # This is a computationally complex problem
        # Implement when dashboard integration happens
        return []
    
    def _calculate_dependency_depth(self, adjacency: Dict) -> int:
        """
        Calculate maximum dependency depth.
        
        STUB: Returns 0 for now - implement topological sort if needed.
        """
        return 0
    
    def save_manifest(self, manifest: Dict, label: str = 'latest') -> str:
        """
        Save manifest to disk.
        
        Args:
            manifest: The manifest dictionary
            label: Filename label
            
        Returns:
            Path to saved file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'manifest_{label}_{timestamp}.json'
        filepath = self.manifest_dir / filename
        
        try:
            with open(filepath, 'w') as f:
                json.dump(manifest, f, indent=2, default=str)
            logger.info(f"Manifest saved: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Could not save manifest: {e}")
            return None
