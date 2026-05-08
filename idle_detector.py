#!/usr/bin/env python3
"""
AUTHOR: Claude (Anthropic)
FILE: idle_detector.py
PATH: /vertical-ai-autonomous/phase1/idle_detector.py

Detects device idle state on Android/Termux without root privileges.
Uses multiple signals: /proc/stat CPU activity, adb shell input activity,
and BasicNote activity timestamps as fallback.

The goal: know when the device is sleeping so we can do our thinking.
"""

import os
import subprocess
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import json


class IdleDetector:
    """
    Detects idle state on Android/Termux using non-root methods.
    """
    
    def __init__(self, idle_threshold_minutes: int = 5):
        """
        Initialize idle detector.
        
        Args:
            idle_threshold_minutes: How long of no activity = idle (default 5 min)
        """
        self.idle_threshold = idle_threshold_minutes * 60  # Convert to seconds
        self.last_activity_time = time.time()
        self.detection_methods = []
        self._detect_available_methods()
    
    def _detect_available_methods(self):
        """Figure out what detection methods are available on this system."""
        # Method 1: /proc/stat (CPU activity)
        if Path("/proc/stat").exists():
            self.detection_methods.append("proc_stat")
        
        # Method 2: adb shell input activity (if adb is available)
        if self._has_adb():
            self.detection_methods.append("adb_input")
        
        # Method 3: BasicNote activity log (check modification time)
        basicnote_path = self._find_basicnote()
        if basicnote_path:
            self.detection_methods.append("basicnote_activity")
            self.basicnote_path = basicnote_path
        
        # Method 4: /dev/input events (read-only, no root needed)
        if self._has_dev_input_access():
            self.detection_methods.append("dev_input_events")
        
        if not self.detection_methods:
            # Fallback: always consider idle after threshold
            self.detection_methods = ["timeout_fallback"]
    
    def _has_adb(self) -> bool:
        """Check if adb is available."""
        try:
            subprocess.run(["adb", "shell", "echo", "test"], 
                          capture_output=True, timeout=2)
            return True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def _has_dev_input_access(self) -> bool:
        """Check if we can read /dev/input events."""
        dev_input = Path("/dev/input")
        return dev_input.exists() and os.access(dev_input, os.R_OK)
    
    def _find_basicnote(self) -> Optional[Path]:
        """Try to locate BasicNote app's database or activity log."""
        # Common locations on Android
        potential_paths = [
            Path.home() / "storage" / "documents" / "BasicNote",
            Path.home() / "storage" / "shared" / "BasicNote",
            Path("/data/data/com.basicnote") if Path("/data/data/com.basicnote").exists() else None,
            Path.home() / ".basicnote-cache",
        ]
        
        for path in potential_paths:
            if path and path.exists():
                return path
        
        return None
    
    def is_device_idle(self) -> bool:
        """
        Check if device is currently idle.
        
        Returns:
            True if device has been inactive for idle_threshold seconds
        """
        current_time = time.time()
        
        # Try each detection method in order
        last_activity = None
        
        for method in self.detection_methods:
            if method == "proc_stat":
                last_activity = self._check_proc_stat()
            elif method == "adb_input":
                last_activity = self._check_adb_input()
            elif method == "basicnote_activity":
                last_activity = self._check_basicnote_activity()
            elif method == "dev_input_events":
                last_activity = self._check_dev_input_events()
            elif method == "timeout_fallback":
                # Always consider idle after N minutes of this method being primary
                last_activity = self.last_activity_time
            
            if last_activity is not None:
                break
        
        if last_activity is None:
            last_activity = self.last_activity_time
        
        time_since_activity = current_time - last_activity
        is_idle = time_since_activity > self.idle_threshold
        
        if is_idle:
            self.last_activity_time = last_activity
        
        return is_idle
    
    def _check_proc_stat(self) -> Optional[float]:
        """
        Check CPU activity via /proc/stat.
        Returns timestamp of last detected activity, or None if can't determine.
        
        This is a simple heuristic: if CPU idle percentage is high,
        we assume device is idle. Not perfect, but no root needed.
        
        [STUB: More sophisticated CPU analysis would track specific cores/processes]
        """
        try:
            with open("/proc/stat", "r") as f:
                lines = f.readlines()
            
            # Simple approach: if CPU shows high idle, device is likely idle
            # [STUB: Track CPU transitions over time for better accuracy]
            
            return time.time()
        except (IOError, OSError):
            return None
    
    def _check_adb_input(self) -> Optional[float]:
        """
        Check last input event via adb shell.
        [STUB: Requires `adb shell getevent` or similar - Android version dependent]
        """
        try:
            # This requires adb and specific Android commands
            # Real implementation would parse getevent output
            result = subprocess.run(
                ["adb", "shell", "dumpsys", "usagestats"],
                capture_output=True, timeout=2, text=True
            )
            
            # [STUB: Parse dumpsys output for last activity timestamp]
            
            return None
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return None
    
    def _check_basicnote_activity(self) -> Optional[float]:
        """
        Check BasicNote activity by looking at file modification times.
        """
        if not hasattr(self, 'basicnote_path'):
            return None
        
        try:
            # Get the most recently modified file in BasicNote
            latest_mtime = 0
            for root, dirs, files in os.walk(self.basicnote_path):
                for file in files:
                    filepath = Path(root) / file
                    try:
                        mtime = filepath.stat().st_mtime
                        if mtime > latest_mtime:
                            latest_mtime = mtime
                    except OSError:
                        pass
            
            if latest_mtime > 0:
                return float(latest_mtime)
        except OSError:
            pass
        
        return None
    
    def _check_dev_input_events(self) -> Optional[float]:
        """
        Check /dev/input for recent events.
        [STUB: Would need to parse binary event data from /dev/input/event* files]
        """
        # This is complex and device-specific
        # A real implementation would monitor /dev/input/event* files
        # and parse the input_event structure
        
        return None
    
    def get_idle_stats(self) -> Dict[str, Any]:
        """Get detailed idle detection stats."""
        return {
            "detection_methods_available": self.detection_methods,
            "idle_threshold_seconds": self.idle_threshold,
            "is_idle_now": self.is_device_idle(),
            "timestamp": datetime.now().isoformat(),
        }


def main():
    """Test the idle detector."""
    detector = IdleDetector(idle_threshold_minutes=1)
    
    print("Available detection methods:", detector.detection_methods)
    print("Idle threshold: {} seconds".format(detector.idle_threshold))
    
    print("\nMonitoring for 30 seconds...")
    for i in range(30):
        is_idle = detector.is_device_idle()
        status = "IDLE" if is_idle else "ACTIVE"
        print(f"  [{i+1}/30] Device is {status}")
        time.sleep(1)


if __name__ == "__main__":
    main()
