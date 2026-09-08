import pyautogui
import time

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

def handle_typing_command(command: str):
    command_lower = command.lower().strip()

    # Type text
    if command_lower.startswith("type "):
        text = command[5:]  # get text after "type "
        time.sleep(0.5)
        pyautogui.typewrite(text, interval=0.05)
        return f"Typed: {text}"

    # Press Enter
    if any(phrase in command_lower for phrase in ["press enter", "hit enter", "enter key"]):
        pyautogui.press("enter")
        return "Pressed Enter, Boss."

    # Press Escape
    if any(phrase in command_lower for phrase in ["press escape", "press esc", "escape key"]):
        pyautogui.press("escape")
        return "Pressed Escape, Boss."

    # Press Tab
    if any(phrase in command_lower for phrase in ["press tab", "tab key"]):
        pyautogui.press("tab")
        return "Pressed Tab, Boss."

    # Press Space
    if any(phrase in command_lower for phrase in ["press space", "space key"]):
        pyautogui.press("space")
        return "Pressed Space, Boss."

    # Copy — Ctrl+C
    if any(phrase in command_lower for phrase in ["press ctrl c", "copy", "ctrl c"]):
        pyautogui.hotkey("ctrl", "c")
        return "Copied, Boss."

    # Paste — Ctrl+V
    if any(phrase in command_lower for phrase in ["press ctrl v", "paste", "ctrl v"]):
        pyautogui.hotkey("ctrl", "v")
        return "Pasted, Boss."

    # Undo — Ctrl+Z
    if any(phrase in command_lower for phrase in ["press ctrl z", "undo", "ctrl z"]):
        pyautogui.hotkey("ctrl", "z")
        return "Undone, Boss."

    # Save — Ctrl+S
    if any(phrase in command_lower for phrase in ["press ctrl s", "save file", "ctrl s"]):
        pyautogui.hotkey("ctrl", "s")
        return "Saved, Boss."

    # Select all — Ctrl+A
    if any(phrase in command_lower for phrase in ["select all", "ctrl a"]):
        pyautogui.hotkey("ctrl", "a")
        return "Selected all, Boss."

    # Screenshot
    if any(phrase in command_lower for phrase in ["take screenshot", "screenshot"]):
        import os
        path = os.path.join(os.path.expanduser("~"), "Desktop", "screenshot.png")
        pyautogui.screenshot(path)
        return f"Screenshot saved to Desktop, Boss."

    # Press any key
    if command_lower.startswith("press "):
        key = command_lower.replace("press ", "").strip()
        pyautogui.press(key)
        return f"Pressed {key}, Boss."

    return None