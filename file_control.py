import os
import shutil
import subprocess

BASE_DIRS = {
    "desktop": os.path.join(os.path.expanduser("~"), "Desktop"),
    "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
    "documents": os.path.join(os.path.expanduser("~"), "Documents"),
    "pictures": os.path.join(os.path.expanduser("~"), "Pictures"),
    "videos": os.path.join(os.path.expanduser("~"), "Videos"),
    "music": os.path.join(os.path.expanduser("~"), "Music"),
}

def handle_file_command(command: str):
    command_lower = command.lower().strip()

    # Open folder
    if any(word in command_lower for word in ["open folder", "open directory"]):
        for folder_name, folder_path in BASE_DIRS.items():
            if folder_name in command_lower:
                subprocess.Popen(["explorer", folder_path])
                return f"Opening {folder_name} folder, Boss."
        return "Which folder would you like to open, Boss?"

    # List files
    if any(word in command_lower for word in ["list files", "show files", "what's in"]):
        for folder_name, folder_path in BASE_DIRS.items():
            if folder_name in command_lower:
                try:
                    files = os.listdir(folder_path)
                    if files:
                        file_list = "\n".join(f"• {f}" for f in files[:15])
                        return f"Files in {folder_name}:\n{file_list}"
                    else:
                        return f"{folder_name} is empty, Boss."
                except Exception as e:
                    return f"Error reading folder: {str(e)}"
        return "Which folder would you like to list, Boss?"

    # Create folder
    if any(word in command_lower for word in ["create folder", "make folder", "new folder"]):
        words = command.split()
        try:
            # Get folder name after "called" or "named"
            if "called" in words:
                idx = words.index("called")
                folder_name = words[idx + 1]
            elif "named" in words:
                idx = words.index("named")
                folder_name = words[idx + 1]
            else:
                folder_name = words[-1]

            # Decide where to create
            target = BASE_DIRS["desktop"]
            for base_name, base_path in BASE_DIRS.items():
                if base_name in command_lower:
                    target = base_path
                    break

            new_folder = os.path.join(target, folder_name)
            os.makedirs(new_folder, exist_ok=True)
            return f"Folder '{folder_name}' created on {target}, Boss."
        except Exception as e:
            return f"Error creating folder: {str(e)}"

    # Delete file
    if any(word in command_lower for word in ["delete file", "remove file"]):
        words = command.split()
        try:
            file_name = words[-1]
            for base_path in BASE_DIRS.values():
                full_path = os.path.join(base_path, file_name)
                if os.path.exists(full_path):
                    os.remove(full_path)
                    return f"File '{file_name}' deleted, Boss."
            return f"File '{file_name}' not found in common folders, Boss."
        except Exception as e:
            return f"Error deleting file: {str(e)}"

    # Delete folder
    if any(word in command_lower for word in ["delete folder", "remove folder"]):
        words = command.split()
        try:
            folder_name = words[-1]
            for base_path in BASE_DIRS.values():
                full_path = os.path.join(base_path, folder_name)
                if os.path.exists(full_path):
                    shutil.rmtree(full_path)
                    return f"Folder '{folder_name}' deleted, Boss."
            return f"Folder '{folder_name}' not found, Boss."
        except Exception as e:
            return f"Error deleting folder: {str(e)}"

    return None
    