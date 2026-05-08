# Vertical AI Architecture

## Version Control
- **Version:** 0.1.0-ALPHA
- **Branch:** main
- **Last Updated:** 2026-05-07

## Overview
This document outlines the architectural design for the Vertical AI Backend (Motherbrain Swarm) and its integration into a cross-platform ecosystem. The core philosophy is the "Sinister Strategy" or "Left Hand Path," emphasizing autonomous evolution, power synthesis, and efficient communication.

## Key Components

### 1. Swarm Backend (`systems/vertical_backend.py`)
   - **Framework:** Flask with CORS enabled.
   - **Core Logic:** Orchestrates a swarm of 8 specialized personas.
   - **Functionality:**
     - Analyzes business/idea models based on user prompts.
     - Fetches real-time market data (crypto prices, news summaries).
     - Facilitates persona-driven arguments and critiques.
     - Synthesizes predictions and strategic recommendations.
     - Handles file uploads.
     - Streams responses using NDJSON format.
   - **Persona Management:** Uses `swarm_engine.py` to manage persona interactions.
   - **Market Intel:** Integrates with `market_intelligence.py`.

### 2. Persona Swarm (`systems/swarm_engine.py`)
   - **Design:** 8 distinct personas with unique roles, personalities, and traits (Chairman, Tech Guru, Red Team, Market Oracle, Growth Hacker, Ethics Bot, Architect, Liquidator).
   - **Interaction Model:** Personas engage in critical dialogue, building upon and critiquing each other's analyses.
   - **LLM Integration:** Communicates with Ollama for persona generation and response synthesis.
   - **Prediction Engine:** A dedicated function synthesizes swarm output and market data for final predictions.

### 3. Market Intelligence (`systems/market_intelligence.py`)
   - **Data Sources:** Primarily fetches crypto prices (BTC, ETH, SOL) via CoinGecko API as a proxy for market sentiment.
   - **Simulated Trends:** Includes generalized market trend summaries.
   - **Extensibility:** Designed to integrate with future search APIs or scrapers for broader market data.

### 4. Communication Protocol: Xenolang
   - **Purpose:** High-compression communication protocol for efficient agent-to-agent and agent-to-backend messaging.
   - **Opcodes:** Utilizes 2-character opcodes (e.g., `1A:CODE:9`) to minimize token usage and latency, crucial for power consumption and NPU cycle preservation.
   - **Integration:** All inter-agent and backend-to-agent communication will leverage Xenolang. Development of `xenolang_bridge.py` and `agent_integrations.py` is planned.

### 5. Cross-Platform Strategy
   - **Target Platforms:** Android, iOS, Windows, Linux.
   - **Core Technologies:
     - CUMB Tech (placeholder for cross-platform bridging/data sync)
     - TensorFlow (for on-device ML models, potential inference)
     - Three.js (for 3D rendering and immersive UIs)
     - AR.js (for Augmented Reality experiences)
   - **Interface:** Aim for a unified, interactive, and visually rich interface across all platforms.

### 6. Existing System Integrations (To be implemented)
   - **Molt:** Quality watchdog, provides code audits and feedback.
   - **Higgins:** Behavioral input and system coordination.
   - **JaneBot:** Data streams and analysis.
   - **Codebase Evolution Daemon:** Background maintenance and analysis.

## Architectural Goals
- **Autonomy:** Enable agents to evolve and self-optimize.
- **Efficiency:** Minimize resource consumption (NPU cycles, battery, tokens).
- **Scalability:** Support a growing number of agents and complex workflows.
- **Intelligence Synthesis:** Combine diverse AI perspectives for superior decision-making.
- **Immersive Interfacing:** Provide cutting-edge UI/UX across all target platforms.
