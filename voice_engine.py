import speech_recognition as sr
import requests
import pygame
import edge_tts
import asyncio
import os
import time

WAKE_WORD = "jarvis"
JARVIS_URL = "http://127.0.0.1:5000/chat"
VOICE = "en-GB-RyanNeural"
VOICE_RATE = "+5%"
VOICE_PITCH = "-5Hz"

def speak(text: str):
    """Speak text using Edge TTS neural voice."""
    async def _speak():
        tts = edge_tts.Communicate(text, voice=VOICE, rate=VOICE_RATE, pitch=VOICE_PITCH)
        await tts.save("response.mp3")
    
    asyncio.run(_speak())
    pygame.mixer.init()
    pygame.mixer.music.load("response.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        time.sleep(0.1)
    pygame.mixer.music.unload()

def listen_once(recognizer, mic, timeout=5) -> str:
    """Listen for one voice command."""
    try:
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("[JARVIS] Listening...")
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=8)
        text = recognizer.recognize_google(audio, language="en-US")
        print(f"[YOU] {text}")
        return text.lower()
    except sr.WaitTimeoutError:
        return ""
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"[ERROR] {e}")
        return ""

def send_to_jarvis(message: str) -> str:
    """Send message to JARVIS Flask API."""
    try:
        response = requests.post(
            JARVIS_URL,
            json={"message": message},
            timeout=60
        )
        return response.json().get("reply", "I could not process that, Boss.")
    except Exception as e:
        return f"Connection error: {str(e)}"

def run_voice_engine():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    print("[JARVIS] Voice engine started. Say 'JARVIS' to wake me up.")
    speak("Voice engine is active, Boss. Say JARVIS to wake me up.")

    while True:
        # Step 1 — Listen for wake word
        wake_text = listen_once(recognizer, mic, timeout=5)

        if WAKE_WORD not in wake_text:
            continue

        # Step 2 — Wake word detected
        print("[JARVIS] Wake word detected!")
        speak("Yes Boss?")

        # Step 3 — Listen for command
        command = listen_once(recognizer, mic, timeout=8)

        if not command:
            speak("I didn't catch that, Boss. Please try again.")
            continue

        print(f"[COMMAND] {command}")

        # Step 4 — Stop listening command
        if any(word in command for word in ["stop listening", "go to sleep", "goodbye"]):
            speak("Going to sleep, Boss. Say JARVIS to wake me up.")
            continue

        # Step 5 — Send to JARVIS and speak reply
        speak("Let me check that for you, Boss.")
        reply = send_to_jarvis(command)
        print(f"[JARVIS] {reply}")
        speak(reply)

def send_to_jarvis(message: str) -> str:
    """Send message to JARVIS Flask API."""
    try:
        response = requests.post(
            JARVIS_URL,
            json={"message": f"{message} (give a short 1-2 sentence answer only)"},
            timeout=60
        )
        return response.json().get("reply", "I could not process that, Boss.")
    except Exception as e:
        return f"Connection error: {str(e)}"

if __name__ == "__main__":
    run_voice_engine()
