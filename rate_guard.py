#!/usr/bin/env python3
"""
Laila Rate Guard - Model rotation for free OpenRouter models
Helps Laila avoid rate limits by automatically switching between models.
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path

class ModelRotator:
    def __init__(self, models=None, limit_per_day=200):
        self.models = models or [
            "nvidia/nemotron-3-nano-30b-a3b:free",
            "qwen/qwen3-coder:free",
            "deepseek/deepseek:free",
            "openrouter/free"
        ]
        self.limit_per_day = limit_per_day
        self.state_file = Path.home() / ".openclaw" / ".rate_guard_state.json"
        self.state = self._load_state()
    
    def _load_state(self):
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text())
            except:
                pass
        return {
            "current_index": 0,
            "request_count": 0,
            "last_reset": datetime.now().isoformat(),
            "model_history": []
        }
    
    def _save_state(self):
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(json.dumps(self.state, indent=2))
    
    def get_current_model(self):
        return self.models[self.state["current_index"]]
    
    def record_request(self):
        self.state["request_count"] += 1
        self._save_state()
    
    def should_switch(self):
        return self.state["request_count"] >= (self.limit_per_day * 0.8)
    
    def switch_to_next(self):
        old_model = self.get_current_model()
        self.state["current_index"] = (self.state["current_index"] + 1) % len(self.models)
        self.state["request_count"] = 0
        self.state["last_reset"] = datetime.now().isoformat()
        self.state["model_history"].append({
            "from": old_model,
            "to": self.get_current_model(),
            "timestamp": datetime.now().isoformat(),
            "reason": "rate_limit_approached"
        })
        self._save_state()
        return self.get_current_model()
    
    def reset_daily(self):
        """Reset request count if it's a new day"""
        last_reset = datetime.fromisoformat(self.state["last_reset"])
        if datetime.now().date() > last_reset.date():
            self.state["request_count"] = 0
            self.state["last_reset"] = datetime.now().isoformat()
            self._save_state()
    
    def get_status(self):
        return {
            "current_model": self.get_current_model(),
            "requests_today": self.state["request_count"],
            "limit": self.limit_per_day,
            "should_switch": self.should_switch(),
            "history_count": len(self.state["model_history"])
        }

if __name__ == "__main__":
    rotator = ModelRotator()
    print(f"Current model: {rotator.get_current_model()}")
    print(f"Status: {rotator.get_status()}")
