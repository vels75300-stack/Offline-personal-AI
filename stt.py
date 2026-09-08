"""
Speech-to-Text using OpenAI Whisper — fully offline
"""

import whisper
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import tempfile
import os

# Load Whisper model (tiny = fast, base = more accurate)
model = whisper.load_model("tiny")  # 75MB — faster download

SAMPLE_RATE = 16000
DURATION = 5  # seconds to record


def record_audio() -> str:
    """Record audio from mic and return temp file path."""
    print("🎤 Listening...")
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )
    sd.wait()
    print("✅ Recording done!")

    # Save to temp file
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    wav.write(tmp.name, SAMPLE_RATE, audio)
    return tmp.name


def transcribe(audio_path: str) -> str:
    """Transcribe audio file to text using Whisper."""
    result = model.transcribe(audio_path, language="en")
    os.unlink(audio_path)  # delete temp file
    return result["text"].strip()


def listen() -> str:
    """Full pipeline: record → transcribe → return text."""
    audio_path = record_audio()
    text = transcribe(audio_path)
    print(f"🗣 You said: {text}")
    return text


# Test it
if __name__ == "__main__":
    text = listen()
    print(f"Result: {text}")
