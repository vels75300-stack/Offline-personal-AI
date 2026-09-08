"""
Handles session memory persisted to memory.json
"""

import json
import os
from datetime import datetime

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "memory.json")


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_memory(user_message: str, reply: str):
    memory = load_memory()
    memory.append({
        "timestamp": datetime.now().isoformat(),
        "user": user_message,
        "assistant": reply
    })
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)


def clear_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump([], f)
