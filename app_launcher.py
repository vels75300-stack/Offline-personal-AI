import subprocess
import os
import time
import pyautogui
import win32gui
import win32con

APPS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "notepad": r"C:\Windows\System32\notepad.exe",
    "vscode": r"C:\Users\VEL MURUGAN\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "explorer": r"C:\Windows\explorer.exe",
    "calculator": r"C:\Windows\System32\calc.exe",
    "task manager": r"C:\Windows\System32\taskmgr.exe",
    "paint": r"C:\Windows\System32\mspaint.exe",
    "spotify": r"C:\Users\VEL MURUGAN\AppData\Roaming\Spotify\Spotify.exe",
    "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
}

OPEN_KEYWORDS = ["open", "launch", "start", "run"]

APP_WINDOW_TITLES = {
    "notepad": "Notepad",
    "vscode": "Visual Studio Code",
    "paint": "Paint",
    "word": "Word",
    "excel": "Excel",
}

def focus_window(title_keyword: str):
    hwnd = None
    def callback(h, _):
        nonlocal hwnd
        if win32gui.IsWindowVisible(h):
            title = win32gui.GetWindowText(h)
            if title_keyword.lower() in title.lower():
                hwnd = h
    win32gui.EnumWindows(callback, None)
    
    if hwnd:
        # Get window position and click its title bar
        try:
            rect = win32gui.GetWindowRect(hwnd)
            x = (rect[0] + rect[2]) // 2
            y = rect[1] + 20  # click title bar
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.3)
            pyautogui.click(x, y)
            time.sleep(0.3)
            return True
        except:
            pass
    return False

def launch_app(command: str):
    command_lower = command.lower().strip()

    if not any(keyword in command_lower for keyword in OPEN_KEYWORDS):
        return None

    type_text = None
    if " and type " in command_lower:
        parts = command.split(" and type ")
        command_lower = parts[0].lower()
        type_text = parts[1].strip()

    for app_name, app_path in APPS.items():
        if app_name in command_lower:
            try:
                subprocess.Popen([app_path])
                if type_text:
                    time.sleep(2)
                    window_title = APP_WINDOW_TITLES.get(app_name, app_name)
                    focused = focus_window(window_title)
                    time.sleep(0.5)
                    if focused:
                        pyautogui.typewrite(type_text, interval=0.05)
                        return f"Opened {app_name} and typed: {type_text}, Boss."
                    else:
                        return f"Opened {app_name} but could not focus window, Boss."
                return f"Opening {app_name}, Boss."
            except Exception as e:
                return f"Failed to open {app_name}: {str(e)}"

    return None