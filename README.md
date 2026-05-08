# Codebase Evolution Engine - Phase 1

**A self-aware daemon that maintains and evolves your code city when you're not looking.**

This is the foundation of an autonomous system that monitors your codebase, extracts your commitments, tracks file relationships, and generates insights during device idle time—all without getting in your way when you're actively coding.

---

## What This Actually Does

The **Codebase Evolution Daemon** runs in the background on your Android/Termux device. When it detects that you're not actively using the phone, it wakes up and:

1. **Scans your codebase structure** – builds a map of files, dependencies, and relationships
2. **Tracks files semantically** – remembers files even if you move, rename, or partially change them
3. **Extracts your promises** – listens to BasicNote transcripts and code comments for commitments you've made
4. **Generates a state manifest** – creates a comprehensive JSON snapshot of everything it learned
5. **Produces insights and recommendations** – tells you what it thinks needs attention
6. **Stores everything for learning** – keeps historical snapshots so the system improves over time

The **gamified dashboard** lets you visualize all this. It looks like you're looking at a living system that knows what it's doing.

---

## Architecture Overview

```
┌─────────────────────────────────────────┐
│   Main Daemon (codebase_evolution_daemon.py)
│   - Orchestrates everything
│   - Monitors device idle state
│   - Triggers analysis cycles
└──────────────┬──────────────────────────┘
               │
    ┌──────────┼──────────┬─────────────┬──────────────┐
    │          │          │             │              │
    v          v          v             v              v
  Idle      Graph       File         Promise       State
 Detector   Scanner     Tracker       Logger      Manifest
   │          │          │             │              │
    └──────────┴──────────┴─────────────┴──────────────┘
               │
               v
    ┌──────────────────────┐
    │  State Persistence   │
    │  .evolution_state/   │
    └──────────────────────┘
               │
               v
    ┌──────────────────────┐
    │ Dashboard.html       │
    │ Visualization        │
    └──────────────────────┘
```

### Subsystems

#### IdleDetector
Determines when your phone is not in active use. Uses:
- `/proc/stat` to check CPU activity (light and doesn't need root)
- BasicNote file modification times (proxy for user activity)
- ADB integration if available (screen lock state, for higher accuracy)

Gracefully falls back when methods aren't available.

#### CodebaseGraphScanner
Builds a complete dependency graph of your codebase. Understands:
- Python imports (`import`, `from...import`)
- JavaScript imports and requires
- HTML script/link references
- Bash source statements
- JSON external references

Creates a map where files are nodes and imports are edges. Also extracts metadata: file size, line count, last modified, type.

#### FileTracker
Uses semantic fingerprinting to remember files. Even if you move a file from `src/core/engine.py` to `lib/engine.py`, the system still knows it's the same file because:
- Content hash (SHA256) stays the same
- Function signatures are extracted and stored
- Original path is recorded

Automatically detects moved files and can rebuild broken imports.

#### PromiseLogger
Listens for your commitments. Extracts from:
- **BasicNote transcripts** – looks for patterns like "we should X", "need to Y", "will implement Z"
- **Code comments** – TODO, FIXME, @needs-refactor marks
- **Conversation history** – references to past projects, future work

Creates placeholder tasks automatically so nothing gets forgotten.

#### StateManifestGenerator
Synthesizes everything into a JSON document containing:
- Codebase structure (files, types, directories)
- File status (tracking info, moved files)
- Dependency analysis (connected files, complexity metrics)
- Promises summary (open commitments)
- Metrics (code size, complexity, file distribution)
- Human-readable insights (observations about the codebase)
- Recommendations (what needs attention next)

---

## Installation & Setup

### Prerequisites
- Termux or adb shell access on Android
- Python 3.7+
- Ollama running locally (optional, for future phases)
- BasicNote app (or alternative note-taking setup)

### Quick Start

```bash
# 1. Clone or copy files to your Code City root
cd ~/vertical-ai
mkdir -p systems
cp codebase_evolution_daemon.py systems/
cp idle_detector.py systems/
cp codebase_graph_scanner.py systems/
cp file_tracker.py systems/
cp promise_logger.py systems/
cp state_manifest.py systems/
cp dashboard.html systems/

# 2. Make daemon executable
chmod +x systems/codebase_evolution_daemon.py

# 3. Set up environment variables (optional, defaults work)
export VERTICAL_AI_ROOT=~/vertical-ai
export OLLAMA_HOST=http://localhost:11434
export IDLE_THRESHOLD=300  # 5 minutes
export VERBOSE=false

# 4. Test with dry run
cd systems
python3 codebase_evolution_daemon.py --dry-run --single-run

# 5. View the gamified dashboard
# Open dashboard.html in your browser
# It automatically polls for latest_state.json
```

### Environment Variables

```bash
VERTICAL_AI_ROOT      # Root directory of your Code City (default: ~/vertical-ai)
OLLAMA_HOST          # Ollama server URL (default: http://localhost:11434)
OLLAMA_MODEL         # Model to use (default: deepseek)
BASICNOTE_PATH       # Path to BasicNote data (default: ~/Documents/BasicNote)
IDLE_THRESHOLD       # Seconds of inactivity = idle (default: 300)
RUN_INTERVAL         # Check idle state every N seconds (default: 30)
VERBOSE              # Enable verbose logging (default: false)
```

---

## Running the Daemon

### Interactive Mode (for debugging)
```bash
python3 codebase_evolution_daemon.py --verbose
```

This prints logs to console. Great for watching what's happening during first run.

### Background Mode (production)
```bash
nohup python3 codebase_evolution_daemon.py > daemon.log 2>&1 &
```

Or use Termux's boot script to auto-start:
```bash
# STUB: You need to set this up
# Create ~/.termux/boot/ startup script
# Add: cd ~/vertical-ai/systems && python3 codebase_evolution_daemon.py
```

### Single Run (testing)
```bash
python3 codebase_evolution_daemon.py --single-run
```

Runs one analysis cycle and exits. Perfect for testing.

### Dry Run (safe)
```bash
python3 codebase_evolution_daemon.py --dry-run --single-run
```

Performs full analysis but doesn't write state to disk. Safe for testing on unfamiliar systems.

---

## Output Files

All state is stored in `.evolution_state/`:

```
~/vertical-ai/.evolution_state/
├── latest_state.json              # Latest analysis cycle (used by dashboard)
├── snapshot_YYYYMMDD_HHMMSS_N.json # Timestamped archive of cycle N
├── file_registry.json             # File tracking database
├── promises_log.json              # All extracted promises
└── daemon_YYYYMMDD_HHMMSS.log    # Daemon log file
```

### latest_state.json Structure

```json
{
  "metadata": {
    "generated_at": "2024-01-15T14:32:45.123456",
    "analysis_cycle": 5,
    "code_city_root": "/home/user/vertical-ai"
  },
  "codebase_structure": {
    "total_files": 127,
    "file_types": {"py": 45, "js": 23, "html": 8, "md": 3},
    "directories": 18,
    "largest_files": [...]
  },
  "file_status": {
    "total_tracked": 127,
    "size_bytes_total": 5432100,
    "size_mb": 5.18,
    "by_type": {...}
  },
  "dependencies": {
    "total_dependencies": 342,
    "most_imported": [...],
    "most_importing": [...],
    "circular_dependencies": [],
    "dependency_depth": 8
  },
  "promises": {
    "total": 12,
    "new_this_cycle": 2,
    "by_source": {"basicnote": 8, "code_comment": 4},
    "recent_promises": [...]
  },
  "metrics": {
    "code_lines": 8934,
    "average_file_lines": 70,
    "file_size_distribution": {...},
    "promise_density": 0.094
  },
  "insights": [
    "High promise density - many planned features - prioritize!",
    "4 very large files detected - candidates for refactoring"
  ],
  "recommendations": [
    {
      "category": "testing",
      "priority": "high",
      "action": "Create test files",
      "reason": "No test files detected"
    }
  ]
}
```

---

## The Dashboard

Open `dashboard.html` in a browser. It:

- **Polls for updates** – checks `latest_state.json` every 5 seconds
- **Shows live metrics** – file counts, dependencies, promises
- **Visualizes structure** – file type distribution, size charts
- **Displays insights** – human-readable observations
- **Lists recommendations** – actionable next steps
- **Gamified UI** – industrial control room aesthetic with neon colors

The dashboard is **completely client-side** – it just reads JSON files. No backend needed.

### Viewing Locally

Option 1: Serve locally and open in browser
```bash
cd ~/vertical-ai/systems
python3 -m http.server 8000
# Open http://localhost:8000/dashboard.html
```

Option 2: Open directly in file system
```bash
open dashboard.html  # macOS
xdg-open dashboard.html  # Linux
# On Android/Termux, use your browser's "Open File" function
```

---

## Understanding the System

### What "Idle" Means

The system considers your device **idle** when:
- CPU activity (from `/proc/stat`) is low
- No files in your Code City directory changed recently (< 30 seconds)
- Screen is locked (if ADB is available)

At least 2 of these signals must agree, AND inactivity must exceed your threshold (default 5 minutes).

### What Gets Analyzed

During each idle cycle, the daemon:
1. Scans all files in `VERTICAL_AI_ROOT` (recursively)
2. Skips hidden dirs (`.git`, `.evolution_state`, etc.) and large binary files
3. Extracts language-specific metadata
4. Builds dependency map by parsing imports
5. Tracks file integrity via hashes
6. Extracts promises from available sources

Total time: typically 2-5 seconds for a small codebase, up to 30s for large ones.

### File Tracking Details

When you move a file:
1. New location is scanned, hash is computed
2. Hash is found in registry → file marked as moved
3. Next analysis cycle detects the move
4. Original path is stored for history

If you delete a file:
1. Hash is still in registry but marked "missing"
2. Future analysis cycles know to ignore it
3. History is preserved (file can be undeleted from version control)

---

## Phase 1 Limitations & Stubs

This is Phase 1 – a foundation. Some features are stubbed for you to implement:

### ADB Setup (for screen lock detection)
```python
# In idle_detector.py, line ~150
def _is_screen_locked(self) -> Optional[bool]:
    # STUB: This command varies by Android version
    # You need to:
    # 1. Enable USB debugging on your phone
    # 2. Connect via ADB
    # 3. Test different commands for your Android version
```

**What you need to do:**
- Enable Developer Options on your phone
- Enable USB debugging
- Test: `adb shell dumpsys power | grep mScreenOn`
- Different Android versions may need different commands

### BasicNote Integration
```python
# In promise_logger.py, line ~80
def _extract_from_basicnote(self) -> List[Dict]:
    # STUB: You need to provide BasicNote access
    # Questions to answer:
    # 1. Is BasicNote a file we can read?
    # 2. What format is it in?
    # 3. Does it export to JSON/TXT?
```

**What you need to do:**
- Check if BasicNote stores data as files (yes: where?)
- Check if it has an export feature
- If it's app-only storage, you might need adb to pull files
- Or maintain a separate transcript export system

### Termux Auto-Start
```bash
# STUB: Need to set up daemon to run at boot
# Termux doesn't have systemd, so we need:
# 1. A boot script in ~/.termux/boot/
# 2. Or a Termux:Boot app integration
# 3. Or manual startup from your shell config
```

**What you need to do:**
- Create `~/.termux/boot/start_evolution.sh`
- Add daemon startup command
- Make it executable: `chmod +x ~/.termux/boot/start_evolution.sh`

---

## Extending Phase 1

### Adding Custom Metrics
In `state_manifest.py`, extend `_calculate_metrics()`:

```python
def _calculate_metrics(self, ...):
    # Add your custom metrics here
    return {
        'code_lines': ...,
        'your_metric_here': your_calculation(),
    }
```

### Adding Custom Insights
In `state_manifest.py`, extend `_generate_insights()`:

```python
def _generate_insights(self, ...):
    insights = []
    # Your insight logic
    if some_condition:
        insights.append("Your observation here")
    return insights
```

### Processing Promises Automatically
In `state_manifest.py`, extend `_generate_recommendations()`:

```python
def _generate_recommendations(self, ...):
    recommendations = []
    # Pull from promises and create tasks
    for promise in all_promises:
        recommendations.append({
            'action': f'Process: {promise["text"]}',
            ...
        })
    return recommendations
```

---

## Troubleshooting

### Daemon Not Starting
```bash
# Check Python is installed
python3 --version

# Check imports work
python3 -c "import idle_detector"  # Should print nothing if OK

# Run with verbose to see errors
VERBOSE=true python3 codebase_evolution_daemon.py --single-run
```

### Dashboard Shows No Data
```bash
# Check that latest_state.json was created
ls -la .evolution_state/
cat .evolution_state/latest_state.json

# Run single-run to generate it
python3 codebase_evolution_daemon.py --single-run

# Check dashboard logs in browser console (F12)
```

### High CPU Usage
- Reduce `RUN_INTERVAL` (check idle state less frequently)
- Reduce `IDLE_THRESHOLD` (trigger analysis faster)
- Add more directories to skip in `_walk_directory()`

### Files Not Being Tracked
- Check `.evolution_state/file_registry.json` exists
- Verify files aren't in skip patterns
- Run `--verbose` to see what's being scanned

---

## Performance Notes

**Typical Analysis Times:**
- 100 files: ~1-2 seconds
- 1000 files: ~5-10 seconds  
- 5000+ files: ~30-60 seconds

**Memory Usage:**
- Base daemon: ~20-30 MB
- Per 100 files: ~1-2 MB (for tracking data)

**Storage:**
- file_registry.json: ~1 KB per tracked file
- Each snapshot: ~100 KB - 1 MB depending on codebase size

---

## Next Steps (Phase 2+)

When Phase 1 proves solid, Phase 2 will add:

- **Learning Loop**: Extract patterns from analysis history
- **Ollama Integration**: Use local LLM for intelligent gap finding
- **WebSocket Bridge**: Real-time connection to equinex frontend
- **Code City Updates**: Automatically update visualization buildings
- **Persona Voting**: Let boardroom personas vote on recommendations
- **Anti-Rube-Goldberg Automation**: Intelligent automation path builder

---

## Philosophy

This daemon embodies a core principle: **code that knows what it is.**

Like water that doesn't need training to be water, this system doesn't need explicit instructions for every scenario. It observes. It learns. It stays out of your way. When you're focused, it's silent. When you're idle, it works.

The goal: A codebase that evolves not because you force it, but because the system knows what needs to happen next.

---

## License

MIT. Do what you want with this. Fork it. Break it. Make it better.

---

## Support & Questions

This is Phase 1. Things will break. That's OK.

When they do:
1. Check `.evolution_state/daemon_*.log` for error messages
2. Run with `--verbose` to see detailed output
3. Check the troubleshooting section above
4. Read the code comments – they explain the "why" behind decisions

The system is designed to be **readable and hackable**. If you want to extend something, the code should tell you how.

Good luck, and may your codebase evolution be unstoppable.

---

*"The greatest teacher is failure. The greatest system is one that never stops learning."*
