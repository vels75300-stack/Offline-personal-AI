"""
Decides which local model should handle a given query.
- llava           -> image/vision queries
- qwen2.5-coder   -> coding queries
- tinyllama       -> everything else (fastest)
"""

CODE_KEYWORDS = ["code", "python", "function", "bug", "error", "debug", "script", "compile"]

def pick_model(user_message: str, has_image: bool = False) -> str:
    if has_image:
        return "llava"

    lower_msg = user_message.lower()
    if any(keyword in lower_msg for keyword in CODE_KEYWORDS):
        return "qwen2.5-coder"

    return "tinyllama"