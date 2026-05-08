# Vertical AI Backend API Specification

## Version Control
- **Version:** 0.1.0-ALPHA
- **Branch:** main
- **Last Updated:** 2026-05-07

## Introduction
This document details the API endpoints for the Vertical AI Backend (Motherbrain Swarm), a Flask-based service facilitating communication between AI personas, market data, and user inputs. It is designed to be streamed via NDJSON for real-time interaction.

## Base URL
`http://localhost:5000` (or the deployed equivalent)

## Endpoints

### 1. `/status` (GET)
   - **Description:** Provides the current status of the backend system, including version information and active personas.
   - **Response:**
     ```json
     {
       "status": "online",
       "system": "Vertical AI Motherbrain",
       "version": "2.0.0-BETA",
       "personas_active": 8
     }
     ```

### 2. `/upload` (POST)
   - **Description:** Accepts file uploads for analysis or data input. Files are stored in the `uploads/` directory.
   - **Request Body:** `multipart/form-data` with a `file` field.
   - **Success Response (200 OK):**
     ```json
     {
       "message": "File <filename> uploaded successfully",
       "path": "uploads/<filename>"
     }
     ```
   - **Error Responses:**
     - `400 Bad Request`: No file part or no selected file.

### 3. `/chat` (POST)
   - **Description:** The main endpoint for interacting with the AI swarm. It takes a user prompt, fetches market data, and orchestrates persona analysis, streaming results.
   - **Request Body:** JSON object.
     ```json
     {
       "prompt": "Your business idea or concept to analyze.",
       "market_query": "Optional: Specific market context (e.g., 'AI stocks', 'crypto trends'). Defaults to 'general'."
     }
     ```
   - **Streaming Response (`application/x-ndjson`):
     Each line is a JSON object indicating the stage or output of the swarm interaction.
     ```json
     {"type": "status", "content": "Fetching real-time market data..."}
     {"type": "market", "content": "Real-time Market Snapshot..."}
     {"type": "status", "content": "Activating the Swarm..."}
     {"type": "persona_start", "name": "The Chairman", "role": "Grand Orchestrator"}
     {"type": "persona_end", "name": "The Chairman", "content": "...persona response..."}
     ...
     {"type": "persona_start", "name": "The Liquidator", "role": "Left Hand Path Executor"}
     {"type": "persona_end", "name": "The Liquidator", "content": "...persona response..."}
     {"type": "status", "content": "Synthesizing final market prediction..."}
     {"type": "prediction", "content": "Final prediction and strategy..."}
     {"type": "done", "content": "Swarm analysis complete."}
     ```
   - **Error Responses:**
     - `400 Bad Request`: No prompt provided.

## Data Formats
- **NDJSON (Newline Delimited JSON):** Used for streaming responses in the `/chat` endpoint.
- **JSON:** Standard format for request bodies and static responses.
