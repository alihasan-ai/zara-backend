import json, os
from datetime import datetime

MEMORY_FILE = "memory_store/conversations.json"

def load_memory(limit=10):
    if not os.path.exists(MEMORY_FILE):
        return []
    with open(MEMORY_FILE) as f:
        data = json.load(f)
    return data[-limit:]

def save_memory(user_msg: str, ai_reply: str):
    memory = load_memory(100)
    memory.append({"role": "user", "content": user_msg,
                   "timestamp": datetime.now().isoformat()})
    memory.append({"role": "assistant", "content": ai_reply,
                   "timestamp": datetime.now().isoformat()})
    os.makedirs("memory_store", exist_ok=True)
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory[-200:], f, indent=2)

def format_history(memory: list) -> str:
    lines = []
    for m in memory:
        role = "Ali" if m["role"] == "user" else "Zara"
        lines.append(f"{role}: {m['content']}")
    return "\n".join(lines)