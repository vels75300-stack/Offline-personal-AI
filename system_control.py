import subprocess
import os

def handle_system_command(command: str):
    command = command.lower().strip()

    # Shutdown
    if any(word in command for word in ["shutdown", "turn off", "power off"]):
        os.system("shutdown /s /t 5")
        return "Shutting down in 5 seconds, Boss."

    # Restart
    if any(word in command for word in ["restart", "reboot"]):
        os.system("shutdown /r /t 5")
        return "Restarting in 5 seconds, Boss."

    # Sleep
    if "sleep" in command:
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return "Going to sleep, Boss."

    # Lock
    if any(word in command for word in ["lock", "lock pc", "lock screen"]):
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return "Locking the system, Boss."

    # Volume up
    if any(word in command for word in ["volume up", "increase volume", "louder"]):
        os.system('powershell -c "(New-Object -ComObject WScript.Shell).SendKeys([char]175)"')
        return "Volume increased, Boss."

    # Volume down
    if any(word in command for word in ["volume down", "decrease volume", "quieter"]):
        os.system('powershell -c "(New-Object -ComObject WScript.Shell).SendKeys([char]174)"')
        return "Volume decreased, Boss."

    # Mute
    if any(word in command for word in ["mute", "silence"]):
        os.system('powershell -c "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"')
        return "Muted, Boss."

    # Unmute
    if "unmute" in command:
        os.system('powershell -c "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"')
        return "Unmuted, Boss."

    # Cancel shutdown
    if any(word in command for word in ["cancel shutdown", "abort shutdown"]):
        os.system("shutdown /a")
        return "Shutdown cancelled, Boss."

    return None