# Vertical AI Backend (Motherbrain Swarm)

## Overview
High-performance AI swarm backend featuring 8 autonomous personas, real-time market data integration, and cross-platform communication via Xenolang. Designed for integration with the Motherbrain ecosystem.

## Version Control
- **Version:** 0.1.0-ALPHA
- **Branch:** main
- **Last Updated:** 2026-05-07

## Repository Structure
```
/vertical-ai/
├── systems/
│   ├── swarm_engine.py          # Core swarm coordination & persona logic
│   ├── market_intelligence.py   # Market data fetching & prediction synth
│   ├── vertical_backend.py      # Flask API, stream handling, swarm endpoint
│   ├── start_backend.sh         # Deployment script
│   └── uploads/                 # File storage
├── docs/                        # Project documentation
│   ├── ARCHITECTURE.md          # System design & Xenolang specs
│   └── API_SPEC.md              # Backend endpoint definitions
└── README.md                    # Project entry
```

## Setup
1. Ensure Ollama is running at `http://localhost:11434`.
2. Install dependencies: `pip install flask flask-cors requests`
3. Launch backend: `./systems/start_backend.sh`
