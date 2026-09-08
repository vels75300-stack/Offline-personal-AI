import os
import time
import subprocess
import datetime
import pyautogui
import win32gui
import win32con

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def open_in_chrome(url: str):
    subprocess.Popen([CHROME, url])

def handle_extra_features(command: str):
    command_lower = command.lower().strip()

    # ── Time & Date ──────────────────────────────────────
    if any(word in command_lower for word in ["what time", "current time", "what's the time"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"The current time is {now}, Boss."

    if any(word in command_lower for word in ["what date", "today's date", "what's the date", "what day"]):
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        return f"Today is {today}, Boss."

    # ── Battery ──────────────────────────────────────────
    if any(word in command_lower for word in ["battery", "battery status", "battery level"]):
        try:
            import psutil
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                charging = "charging" if battery.power_plugged else "not charging"
                return f"Battery is at {percent:.0f}%, {charging}, Boss."
            return "Could not read battery status, Boss."
        except:
            return "psutil not installed. Run: py -3.11 -m pip install psutil"

    # ── Web Search ───────────────────────────────────────
    if any(phrase in command_lower for phrase in ["search google", "google search", "search for"]):
        query = ""
        for phrase in ["search google for", "google search for", "search for"]:
            if phrase in command_lower:
                query = command_lower.split(phrase)[-1].strip()
                break
        if query:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            open_in_chrome(url)
            return f"Searching Google for '{query}', Boss."
        return "What would you like me to search for, Boss?"

    # ── YouTube ──────────────────────────────────────────
    # Search check FIRST
    if "search youtube" in command_lower or ("youtube" in command_lower and "search" in command_lower):
        if "search youtube for" in command_lower:
            query = command_lower.split("search youtube for")[-1].strip()
        elif "search youtube" in command_lower:
            query = command_lower.split("search youtube")[-1].strip()
        elif "youtube" in command_lower and "search" in command_lower:
            query = command_lower.split("search")[-1].strip()
        
        if query:
            url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            open_in_chrome(url)
            return f"Searching YouTube for '{query}', Boss."

    # Open YouTube AFTER search check
    if "open youtube" in command_lower or "youtube" in command_lower:
        open_in_chrome("https://www.youtube.com")
        return "Opening YouTube, Boss."

    # ── Wikipedia ────────────────────────────────────────
    if any(phrase in command_lower for phrase in ["open wikipedia", "search wikipedia"]):
        query = ""
        for phrase in ["open wikipedia for", "search wikipedia for", "wikipedia"]:
            if phrase in command_lower:
                query = command_lower.split(phrase)[-1].strip()
                break
        if query:
            url = f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}"
            open_in_chrome(url)
            return f"Opening Wikipedia for '{query}', Boss."
        open_in_chrome("https://www.wikipedia.org")
        return "Opening Wikipedia, Boss."

    # ── GitHub ───────────────────────────────────────────
    if "open github" in command_lower:
        open_in_chrome("https://www.github.com")
        return "Opening GitHub, Boss."

    # ── Clipboard ────────────────────────────────────────
    if any(phrase in command_lower for phrase in ["copy to clipboard", "copy text"]):
        text = command.split("copy to clipboard")[-1].strip() if "copy to clipboard" in command_lower else command.split("copy text")[-1].strip()
        if text:
            import pyperclip
            pyperclip.copy(text)
            return f"Copied '{text}' to clipboard, Boss."

    if "paste clipboard" in command_lower or "paste from clipboard" in command_lower:
        import pyperclip
        text = pyperclip.paste()
        return f"Clipboard contains: {text}"

    # ── Window Control ───────────────────────────────────
    if any(phrase in command_lower for phrase in ["minimize all", "show desktop"]):
        pyautogui.hotkey("win", "d")
        return "Minimized all windows, Boss."

    if "minimize window" in command_lower:
        pyautogui.hotkey("win", "down")
        return "Window minimized, Boss."

    if "maximize window" in command_lower:
        pyautogui.hotkey("win", "up")
        return "Window maximized, Boss."

    if "close window" in command_lower:
        pyautogui.hotkey("alt", "f4")
        return "Window closed, Boss."

    if "switch window" in command_lower or "alt tab" in command_lower:
        pyautogui.hotkey("alt", "tab")
        return "Switched window, Boss."

    # ── Music Control ────────────────────────────────────
    if any(phrase in command_lower for phrase in ["play music", "next song", "previous song", "pause music", "stop music"]):
        if "play music" in command_lower or "resume music" in command_lower:
            pyautogui.press("playpause")
            return "Playing music, Boss."
        if "pause music" in command_lower or "stop music" in command_lower:
            pyautogui.press("playpause")
            return "Paused music, Boss."
        if "next song" in command_lower:
            pyautogui.press("nexttrack")
            return "Playing next track, Boss."
        if "previous song" in command_lower:
            pyautogui.press("prevtrack")
            return "Playing previous track, Boss."

    return None