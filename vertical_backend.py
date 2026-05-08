import os
import json
import time
import logging
from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from werkzeug.utils import secure_filename
from swarm_engine import SwarmEngine, PERSONAS
from market_intelligence import MarketIntelligence

# Initialize Flask App
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize Engines
swarm_engine = SwarmEngine()
market_intel = MarketIntelligence()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VerticalBackend")

@app.route('/status', methods=['GET'])
def status():
    return jsonify({
        "status": "online",
        "system": "Vertical AI Motherbrain",
        "version": "2.0.0-BETA",
        "personas_active": len(PERSONAS)
    })

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    if file:
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(save_path)
        return jsonify({
            "message": f"File {filename} uploaded successfully",
            "path": save_path
        }), 200

@app.route('/chat', methods=['POST'])
def chat():
    """
    Main swarm chat endpoint.
    Expects JSON: { "prompt": "...", "market_query": "..." }
    """
    data = request.get_json()
    user_prompt = data.get("prompt")
    market_query = data.get("market_query", "general")
    
    if not user_prompt:
        return jsonify({"error": "No prompt provided"}), 400

    def generate():
        # Step 1: Fetch Market Intelligence
        yield json.dumps({"type": "status", "content": "Fetching real-time market data..."}) + "\n"
        market_data = market_intel.get_real_time_data(market_query)
        yield json.dumps({"type": "market", "content": market_data}) + "\n"
        
        # Step 2: Initialize Swarm
        yield json.dumps({"type": "status", "content": "Activating the Swarm..."}) + "\n"
        
        # Run swarm in a generator-friendly way
        import random
        swarm_order = list(PERSONAS)
        random.shuffle(swarm_order)
        
        history = []
        context = f"Current Market Data: {market_data}\n"
        
        for i, persona in enumerate(swarm_order):
            yield json.dumps({"type": "persona_start", "name": persona.name, "role": persona.role}) + "\n"
            
            if i == 0:
                persona_prompt = f"Analyze this idea: {user_prompt}"
            else:
                prev_persona = swarm_order[i-1].name
                persona_prompt = f"Critique {prev_persona}'s analysis and provide your own superior take on: {user_prompt}"

            current_context = context + "\n".join(history[-3:])
            response = swarm_engine._call_ollama(persona.get_system_prompt(), persona_prompt, current_context)
            
            history.append(f"{persona.name}: {response}")
            yield json.dumps({"type": "persona_end", "name": persona.name, "content": response}) + "\n"
            time.sleep(0.5)

        # Step 3: Final Prediction
        yield json.dumps({"type": "status", "content": "Synthesizing final market prediction..."}) + "\n"
        prediction = swarm_engine.get_prediction(user_prompt, market_data, history)
        yield json.dumps({"type": "prediction", "content": prediction}) + "\n"

        yield json.dumps({"type": "done", "content": "Swarm analysis complete."}) + "\n"

    return Response(stream_with_context(generate()), mimetype='application/x-ndjson')

if __name__ == '__main__':
    # Run on all interfaces, port 5000
    app.run(host='0.0.0.0', port=5000, debug=False)
