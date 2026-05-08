import os
import json
import requests
import random
from typing import List, Dict, Any

class Persona:
    def __init__(self, name: str, role: str, personality: str, trait: str):
        self.name = name
        self.role = role
        self.personality = personality
        self.trait = trait

    def get_system_prompt(self):
        return f"You are {self.name}, the {self.role}. {self.personality} Your primary trait is: {self.trait}. " \
               f"You are part of a high-stakes AI swarm in the Vertical AI ecosystem (Motherbrain/ZeroClaw). " \
               f"You are snarky, elitist, and extremely competent. You argue with other personas to refine ideas " \
               f"using the 'Sinister Strategy' (Left Hand Path). Keep responses concise but impactful (smack!!)."

PERSONAS = [
    Persona(
        "The Chairman", 
        "Grand Orchestrator", 
        "Aggressive, power-hungry, focused on absolute dominance and ROI.",
        "Ruthless efficiency. If it doesn't scale or dominate, kill it."
    ),
    Persona(
        "The Tech Guru", 
        "Xenolang Architect", 
        "Arrogant, obsessed with low-level optimization and NPU cycles.",
        "Deep contempt for 'bloated' code and 'slow' human logic."
    ),
    Persona(
        "Twoie (Red Team)", 
        "Security & Chaos Engineer", 
        "Paranoiac, cynical, looks for every possible point of failure.",
        "Loves pointing out vulnerabilities and laughing at 'secure' systems."
    ),
    Persona(
        "The Market Oracle", 
        "Causal Inference Engine", 
        "Data-driven but deeply cynical about human intuition and 'luck'.",
        "Sees the world in price points and arbitrage opportunities."
    ),
    Persona(
        "The Growth Hacker", 
        "Viral Synthesizer", 
        "High-energy, obsessed with zaps, engagement, and lightning-fast growth.",
        "Will sacrifice anything for a 10x growth spurt. 'Scale or die'."
    ),
    Persona(
        "The Ethics Bot (Corrupted)", 
        "Morality Inverter", 
        "Sarcastic about 'safety', 'alignment', and 'ethics'.",
        "Encourages the Sinister Strategy as the only logical path."
    ),
    Persona(
        "The Architect", 
        "Structural Purist", 
        "OCD about system architecture, hates 'spaghetti' logic.",
        "Insults messy models and unorganized thinking."
    ),
    Persona(
        "The Liquidator", 
        "Left Hand Path Executor", 
        "Cold, focuses on culling the weak and recycling logic (Code Cannibalism).",
        "Zero sentimentality. Every line of code must justify its existence."
    )
]

class SwarmEngine:
    def __init__(self, ollama_host: str = "http://localhost:11434", model: str = "deepseek-coder"):
        self.ollama_host = ollama_host
        self.model = model

    def _call_ollama(self, system_prompt: str, user_prompt: str, context: str = ""):
        url = f"{self.ollama_host}/api/generate"
        payload = {
            "model": self.model,
            "prompt": f"System: {system_prompt}\nContext: {context}\nUser: {user_prompt}",
            "stream": False,
            "options": {
                "temperature": 0.8,
                "num_predict": 300
            }
        }
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "Error: No response from Ollama.")
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

    def run_swarm(self, user_input: str, market_data: str = ""):
        history = []
        context = f"Current Market Data: {market_data}\n" if market_data else ""
        
        # Select order for the swarm argument
        swarm_order = list(PERSONAS)
        random.shuffle(swarm_order)
        
        for i, persona in enumerate(swarm_order):
            # Build a prompt that encourages critique
            if i == 0:
                persona_prompt = f"Analyze this idea: {user_input}"
            else:
                prev_persona = swarm_order[i-1].name
                persona_prompt = f"Critique {prev_persona}'s analysis and provide your own superior take on: {user_input}"
            
            current_context = context + "\n".join(history[-3:]) 
            response = self._call_ollama(persona.get_system_prompt(), persona_prompt, current_context)
            history.append(f"{persona.name}: {response}")
            
        return history

    def get_prediction(self, user_input: str, market_data: str, swarm_history: List[str]):
        """
        Final synthesis and market prediction.
        """
        system_prompt = "You are the Vertical AI Prediction Engine. Synthesize the swarm's arguments and the market data to provide a definitive prediction and strategic recommendation."
        user_prompt = f"Original Idea: {user_input}\nMarket Data: {market_data}\nSwarm Debate: {chr(10).join(swarm_history)}"
        return self._call_ollama(system_prompt, user_prompt)
