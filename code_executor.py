import subprocess
import os
import time
import pyautogui
import win32gui
import win32con

CODE_KEYWORDS = [
    "write code", "create code", "generate code",
    "write a program", "create a program",
    "write python", "create python",
    "code for", "program for",
    "write hello world", "create hello world",
    "write a python", "create a python",
    "python program", "python code",
    "python to", "program to",
]

def is_code_request(command: str) -> bool:
    command_lower = command.lower()
    return any(keyword in command_lower for keyword in CODE_KEYWORDS)

def generate_code(user_request: str) -> str:
    """Ask Ollama to generate clean Python code only."""
    import requests
    prompt = (
        f"Write Python code for the following request: {user_request}\n"
        "Rules:\n"
        "1. Return ONLY the Python code\n"
        "2. No explanations, no markdown, no ```python blocks\n"
        "3. Just pure executable Python code\n"
        "4. Add comments to explain each part\n"
    )
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "qwen2.5-coder",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 300,
                    "temperature": 0.3,
                    "num_ctx": 1024,
                }
            },
            timeout=60
        )
        code = response.json().get("response", "").strip()
        # Clean up any markdown if model adds it
        code = code.replace("```python", "").replace("```", "").strip()
        return code
    except Exception as e:
        return f"# Error generating code: {str(e)}"

def focus_window(title_keyword: str) -> bool:
    hwnd = None
    def callback(h, _):
        nonlocal hwnd
        if win32gui.IsWindowVisible(h):
            title = win32gui.GetWindowText(h)
            if title_keyword.lower() in title.lower():
                hwnd = h
    win32gui.EnumWindows(callback, None)

    if hwnd:
        try:
            rect = win32gui.GetWindowRect(hwnd)
            x = (rect[0] + rect[2]) // 2
            y = rect[1] + 20
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            time.sleep(0.3)
            pyautogui.click(x, y)
            time.sleep(0.3)
            return True
        except:
            pass
    return False

def handle_code_request(command: str):
    if not is_code_request(command):
        return None

    print("[JARVIS] Generating code...")

    # Generate code
    code = generate_code(command)
    if not code:
        return "Sorry Boss, I could not generate code for that request."

    # Save to file on Desktop
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    file_name = "jarvis_code.py"
    file_path = os.path.join(desktop, file_name)

    with open(file_path, "w") as f:
        f.write(code)

    print(f"[JARVIS] Code saved to {file_path}")

    # Open VS Code with the file
    vscode_path = r"C:\Users\VEL MURUGAN\AppData\Local\Programs\Microsoft VS Code\Code.exe"
    subprocess.Popen([vscode_path, file_path])
    time.sleep(3)

    # Run the code and capture output
    try:
        result = subprocess.run(
            ["py", "-3.11", file_path],
            capture_output=True,
            text=True,
            timeout=15
        )
        output = result.stdout.strip() or result.stderr.strip()
        if not output:
            output = "Code ran successfully with no output."
    except subprocess.TimeoutExpired:
        output = "Code is running (timeout after 15 seconds)."
    except Exception as e:
        output = f"Error running code: {str(e)}"

    return (
        f"Code generated and saved to Desktop as '{file_name}', Boss.\n\n"
        f"**Code:**\n{code}\n\n"
        f"**Output:**\n{output}"
    )