#!/usr/bin/env python3
"""
AUTHOR: Claude (Autonomous Agent Protocol)
FILENAME: codebase_evolution_daemon.py
PATH: /vertical-ai/systems/codebase_evolution_daemon.py
EXTENSION: .py

The Codebase Evolution Engine - Phase 1 Foundation
A self-aware maintenance daemon that runs during device idle time.
Monitors, learns, tracks, and evolves your codebase like water knows it's wet.

This is the conductor. Everything else is an instrument.
"""

import os
import sys
import json
import time
import logging
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import subprocess

# Local imports (these modules exist in the same directory)
try:
    from idle_detector import IdleDetector
    from codebase_graph_scanner import CodebaseGraphScanner
    from file_tracker import FileTracker
    from promise_logger import PromiseLogger
    from state_manifest import StateManifestGenerator
except ImportError as e:
    print(f"[ERROR] Missing required module: {e}")
    print("Make sure all subsystem modules are in the same directory.")
    sys.exit(1)

# ============================================================================
# CONFIGURATION
# ============================================================================

class EvolutionConfig:
    """
    Configuration container for the daemon.
    Reads from environment, command line, or defaults.
    """
    def __init__(self):
        self.code_city_root = os.getenv(
            'VERTICAL_AI_ROOT',
            os.path.expanduser('~/vertical-ai')
        )
        self.ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
        self.ollama_model = os.getenv('OLLAMA_MODEL', 'deepseek')
        self.basicnote_path = os.getenv(
            'BASICNOTE_PATH',
            os.path.expanduser('~/Documents/BasicNote')
        )
        self.idle_threshold_seconds = int(
            os.getenv('IDLE_THRESHOLD', '300')  # 5 minutes default
        )
        self.run_interval_seconds = int(
            os.getenv('RUN_INTERVAL', '30')  # Check idle every 30 seconds
        )
        self.state_output_dir = os.path.join(self.code_city_root, '.evolution_state')
        self.log_dir = os.path.join(self.code_city_root, '.evolution_logs')
        self.verbose = os.getenv('VERBOSE', 'false').lower() == 'true'

    def validate(self):
        """Ensure all paths exist or can be created."""
        Path(self.state_output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.log_dir).mkdir(parents=True, exist_ok=True)
        
        if not Path(self.code_city_root).exists():
            raise ValueError(f"Code City root does not exist: {self.code_city_root}")


# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging(config: EvolutionConfig, daemon_id: str) -> logging.Logger:
    """
    Configure logging to both file and console.
    Daemon runs silent unless VERBOSE=true.
    """
    logger = logging.getLogger('EvolutionDaemon')
    logger.setLevel(logging.DEBUG if config.verbose else logging.INFO)
    
    # File handler
    log_file = os.path.join(config.log_dir, f'daemon_{daemon_id}.log')
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.DEBUG)
    
    # Console handler (only if verbose)
    if config.verbose:
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    
    # File formatter (always detailed)
    fformatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    fh.setFormatter(fformatter)
    logger.addHandler(fh)
    
    return logger


# ============================================================================
# CORE DAEMON CLASS
# ============================================================================

class CodebaseEvolutionDaemon:
    """
    The main daemon orchestrator.
    
    Responsibilities:
    - Monitor device idle state
    - Trigger analysis cycles when idle
    - Coordinate all subsystems
    - Generate state manifests
    - Store outcomes for learning
    """
    
    def __init__(self, config: EvolutionConfig):
        self.config = config
        self.daemon_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.logger = setup_logging(config, self.daemon_id)
        
        self.logger.info("=" * 80)
        self.logger.info("CODEBASE EVOLUTION DAEMON - PHASE 1 INITIALIZATION")
        self.logger.info("=" * 80)
        self.logger.info(f"Code City Root: {self.config.code_city_root}")
        self.logger.info(f"Ollama Host: {self.config.ollama_host}")
        self.logger.info(f"Idle Threshold: {self.config.idle_threshold_seconds}s")
        
        # Initialize subsystems
        try:
            self.idle_detector = IdleDetector()
            self.graph_scanner = CodebaseGraphScanner(self.config.code_city_root)
            self.file_tracker = FileTracker(self.config.code_city_root)
            self.promise_logger = PromiseLogger(
                self.config.basicnote_path,
                self.config.code_city_root
            )
            self.manifest_generator = StateManifestGenerator(self.config.code_city_root)
            
            self.logger.info("✓ All subsystems initialized")
        except Exception as e:
            self.logger.error(f"Subsystem initialization failed: {e}")
            raise
        
        # State tracking
        self.last_analysis_time = 0
        self.analysis_count = 0
        self.idle_start_time = None
        self.is_currently_idle = False
        self.current_state = {}
    
    def run(self, dry_run: bool = False, single_run: bool = False):
        """
        Main daemon loop.
        
        Args:
            dry_run: If True, analyze but don't write state
            single_run: If True, run one analysis cycle and exit
        """
        self.logger.info(f"Starting daemon loop (dry_run={dry_run}, single_run={single_run})")
        
        try:
            while True:
                try:
                    # Check idle state
                    is_idle = self.idle_detector.is_device_idle(
                        threshold_seconds=self.config.idle_threshold_seconds
                    )
                    
                    if is_idle and not self.is_currently_idle:
                        # Transition to idle
                        self.is_currently_idle = True
                        self.idle_start_time = time.time()
                        self.logger.info(f"🟡 DEVICE IDLE - Starting analysis cycle")
                        
                    elif not is_idle and self.is_currently_idle:
                        # Transition from idle
                        idle_duration = time.time() - self.idle_start_time
                        self.is_currently_idle = False
                        self.logger.info(
                            f"🟢 DEVICE ACTIVE - Completed idle period ({idle_duration:.1f}s)"
                        )
                    
                    # Run analysis if idle and enough time has passed
                    if self.is_currently_idle:
                        if (time.time() - self.last_analysis_time) > 60:  # Analyze every 60s max
                            self._run_analysis_cycle(dry_run=dry_run)
                            self.last_analysis_time = time.time()
                            
                            if single_run:
                                self.logger.info("Single run mode: exiting")
                                break
                    
                    # Sleep before next check
                    time.sleep(self.config.run_interval_seconds)
                    
                except KeyboardInterrupt:
                    self.logger.info("Daemon interrupted by user")
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}", exc_info=True)
                    time.sleep(5)  # Back off on error
        
        finally:
            self.logger.info("=" * 80)
            self.logger.info(f"Daemon shutdown. Total analysis cycles: {self.analysis_count}")
            self.logger.info("=" * 80)
    
    def _run_analysis_cycle(self, dry_run: bool = False):
        """
        Execute one complete analysis cycle.
        This is what happens when the device is idle.
        
        Flow:
        1. Scan codebase graph (dependencies, structure)
        2. Check file integrity (moved files, tracking)
        3. Extract promises (from BasicNote, code comments)
        4. Generate current state manifest
        5. Store outcomes
        """
        self.analysis_count += 1
        cycle_start = time.time()
        
        self.logger.info(f"\n--- ANALYSIS CYCLE #{self.analysis_count} ---")
        
        try:
            # Step 1: Scan the codebase graph
            self.logger.info("Scanning codebase graph...")
            graph = self.graph_scanner.scan()
            self.logger.info(f"  Found {len(graph.get('files', {}))} files")
            self.logger.info(f"  Found {len(graph.get('dependencies', []))} dependencies")
            
            # Step 2: Check file integrity
            self.logger.info("Tracking file integrity...")
            tracked_files = self.file_tracker.scan_and_update()
            moved_files = self.file_tracker.detect_moved_files()
            if moved_files:
                self.logger.warning(f"  Detected {len(moved_files)} moved files - resolving...")
            else:
                self.logger.info("  All files accounted for")
            
            # Step 3: Extract promises
            self.logger.info("Extracting promises and commitments...")
            promises = self.promise_logger.extract_promises()
            self.logger.info(f"  Found {len(promises.get('from_notes', []))} from BasicNote")
            self.logger.info(f"  Found {len(promises.get('from_code', []))} from code comments")
            
            # Step 4: Generate manifest
            self.logger.info("Generating state manifest...")
            manifest = self.manifest_generator.generate(
                codebase_graph=graph,
                tracked_files=tracked_files,
                promises=promises,
                analysis_number=self.analysis_count
            )
            
            # Step 5: Store outcomes
            if not dry_run:
                self._store_outcomes(manifest, graph, promises)
                self.logger.info("✓ State persisted")
            else:
                self.logger.info("[DRY RUN] Would have persisted state")
            
            cycle_duration = time.time() - cycle_start
            self.logger.info(f"✓ Analysis cycle completed in {cycle_duration:.2f}s\n")
            
            self.current_state = manifest
            
        except Exception as e:
            self.logger.error(f"Analysis cycle failed: {e}", exc_info=True)
    
    def _store_outcomes(self, manifest: Dict, graph: Dict, promises: Dict):
        """
        Persist analysis outcomes to disk.
        Creates timestamped snapshots for learning.
        """
        timestamp = datetime.now().isoformat()
        snapshot = {
            'timestamp': timestamp,
            'cycle': self.analysis_count,
            'manifest': manifest,
            'graph': graph,
            'promises': promises
        }
        
        # Store latest snapshot
        latest_file = os.path.join(self.config.state_output_dir, 'latest_state.json')
        with open(latest_file, 'w') as f:
            json.dump(snapshot, f, indent=2, default=str)
        
        # Store timestamped archive
        archive_file = os.path.join(
            self.config.state_output_dir,
            f'snapshot_{self.daemon_id}_{self.analysis_count}.json'
        )
        with open(archive_file, 'w') as f:
            json.dump(snapshot, f, indent=2, default=str)


# ============================================================================
# CLI ENTRY POINT
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description='Codebase Evolution Engine - Phase 1 Daemon',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run daemon normally
  python codebase_evolution_daemon.py
  
  # Run with verbose logging
  VERBOSE=true python codebase_evolution_daemon.py
  
  # Dry run (analyze but don't persist)
  python codebase_evolution_daemon.py --dry-run
  
  # Single analysis cycle then exit
  python codebase_evolution_daemon.py --single-run
        """
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Analyze without persisting state'
    )
    parser.add_argument(
        '--single-run',
        action='store_true',
        help='Run one analysis cycle and exit'
    )
    parser.add_argument(
        '--code-city-root',
        help='Override Code City root directory'
    )
    parser.add_argument(
        '--ollama-host',
        help='Override Ollama host'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Load config
    config = EvolutionConfig()
    if args.code_city_root:
        config.code_city_root = args.code_city_root
    if args.ollama_host:
        config.ollama_host = args.ollama_host
    if args.verbose:
        config.verbose = True
    
    # Validate
    try:
        config.validate()
    except ValueError as e:
        print(f"[ERROR] {e}")
        sys.exit(1)
    
    # Run daemon
    daemon = CodebaseEvolutionDaemon(config)
    daemon.run(dry_run=args.dry_run, single_run=args.single_run)


if __name__ == '__main__':
    main()
