import requests
import subprocess
import os
import threading
from flask import Flask, request, jsonify, render_template
from model_router import pick_model
from rag import retrieve_context
from memory import load_memory, save_memory
from vision import handle_image
from auth import authenticate
import edge_tts
import asyncio
from app_launcher import launch_app
from system_control import handle_system_command
from file_control import handle_file_command
from typing_control import handle_typing_command
from code_executor import handle_code_request, is_code_request
from extra_features import handle_extra_features
from voice_engine import run_voice_engine

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"

JARVIS_SYSTEM_PROMPT = (
    "You are JARVIS, an offline, privacy-focused personal AI assistant built by "
    "Velmurugan S. "
    "IMPORTANT RULES:\n"
    "1. Always respond in English only.\n"
    "2. Keep answers SHORT — maximum 2-3 sentences.\n"
    "3. Be direct and concise like a real assistant.\n"
    "4. Never give long explanations unless specifically asked.\n"
    "5. If asked to open, launch, search or control something — confirm in one sentence.\n"
)


def call_ollama(model: str, prompt: str) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": 80,
            "temperature": 0.7,
            "num_ctx": 512,
        }
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        reply = response.json().get("response", "").strip()

        # Force cut at 3 sentences max
        sentences = reply.replace("!\n", ". ").replace("?\n", ". ").replace(".\n", ". ").split(". ")
        short_reply = ". ".join(sentences[:3]).strip()
        if short_reply and not short_reply.endswith("."):
            short_reply += "."
        return short_reply

    except requests.exceptions.ConnectionError:
        return "[Error] Ollama isn't running. Start it with 'ollama serve'."
    except Exception as e:
        return f"[Error] {str(e)}"


def build_prompt(user_message: str, context: str, memory: list) -> str:
    parts = [JARVIS_SYSTEM_PROMPT]

    if memory:
        recent = memory[-5:]
        history_lines = []
        for turn in recent:
            history_lines.append(f"User: {turn.get('user', '')}")
            history_lines.append(f"JARVIS: {turn.get('assistant', '')}")
        parts.append("Conversation history:\n" + "\n".join(history_lines))

    if context:
        parts.append(f"Relevant knowledge:\n{context}")

    parts.append(f"User: {user_message}\nJARVIS:")

    return "\n\n".join(parts)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # Code executor check — FIRST
    code_result = handle_code_request(user_message)
    if code_result:
        return jsonify({"reply": code_result, "model": "code_executor"})

    # System control check
    system_result = handle_system_command(user_message)
    if system_result:
        return jsonify({"reply": system_result, "model": "system_control"})

    # Extra features check
    extra_result = handle_extra_features(user_message)
    if extra_result:
        return jsonify({"reply": extra_result, "model": "extra_features"})

    # App launcher check
    launch_result = launch_app(user_message)
    if launch_result:
        return jsonify({"reply": launch_result, "model": "app_launcher"})

    # File control check
    file_result = handle_file_command(user_message)
    if file_result:
        return jsonify({"reply": file_result, "model": "file_control"})

    # Typing control check
    typing_result = handle_typing_command(user_message)
    if typing_result:
        return jsonify({"reply": typing_result, "model": "typing_control"})

    # Ignore wake word messages
    if user_message.lower().strip() in ["jarvis", "hey jarvis", "ok jarvis"]:
        return jsonify({"reply": "Yes Boss?", "model": "wake_word"})

    memory = load_memory()
    context = retrieve_context(user_message)
    model = pick_model(user_message)
    full_prompt = build_prompt(user_message, context, memory)
    reply = call_ollama(model, full_prompt)
    save_memory(user_message, reply)

    return jsonify({"reply": reply, "model": model})

@app.route("/vision", methods=["POST"])
def vision():
    return handle_image(request)


def speak_welcome():
    async def _speak():
        tts = edge_tts.Communicate(
            "Good day, Boss. All systems are online. JARVIS is at your service.",
            voice="en-GB-RyanNeural",
            rate="+5%",
            pitch="-5Hz"
        )
        await tts.save("welcome.mp3")
    
    asyncio.run(_speak())
    import pygame
    pygame.mixer.init()
    pygame.mixer.music.load("welcome.mp3")
    pygame.mixer.music.play()
    import time
    time.sleep(5)

if __name__ == "__main__":
    authenticate()
    subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                      "--new-window", "http://127.0.0.1:5000"])
    threading.Thread(target=speak_welcome).start()
    app.run(debug=True, use_reloader=False)

if __name__ == "__main__":
    authenticate()
    subprocess.Popen([r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                      "--new-window", "http://127.0.0.1:5000"])
    threading.Thread(target=speak_welcome).start()
    threading.Thread(target=run_voice_engine, daemon=True).start()
    app.run(debug=True, use_reloader=False)