import os
import shutil
from pathlib import Path
from datetime import datetime

def organize(filename: str, file_class: str):

    # 1. Define Paths
    # Path.home() works cross-platform (Windows, Mac, Linux)
    downloads_dir = Path.home() / "Downloads"
    source_path = downloads_dir / filename
    destination_dir = downloads_dir / file_class
    log_file = downloads_dir / "organize_log.txt"

    # 2. Setup Logging Helper
    def write_log(message: str):
        """Appends a timestamped message to the log file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        try:
            # 'a' creates file if not exists, appends if it does
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(log_entry)
        except IOError as e:
            print(f"CRITICAL: Could not write to log file: {e}")

    # 3. Validate Source File Exists
    if not source_path.exists():
        msg = f"ERROR: Source file not found: '{source_path}'"
        print(msg)
        write_log(msg)
        return

    if not source_path.is_file():
        msg = f"ERROR: Source path is not a file: '{source_path}'"
        print(msg)
        write_log(msg)
        return

    # 4. Check/Create Destination Directory
    if not destination_dir.exists():
        try:
            destination_dir.mkdir(parents=True, exist_ok=True)
            msg = f"CREATE_DIR: Created directory '{destination_dir}'"
            print(msg)
            write_log(msg)
        except OSError as e:
            msg = f"ERROR: Could not create directory '{destination_dir}': {e}"
            print(msg)
            write_log(msg)
            return
    elif not destination_dir.is_dir():
        msg = f"ERROR: Destination path exists but is not a directory: '{destination_dir}'"
        print(msg)
        write_log(msg)
        return

    # 5. Handle Filename Collisions (avoid overwriting)
    destination_path = destination_dir / filename
    counter = 1
    original_stem = destination_path.stem
    suffix = destination_path.suffix
    
    while destination_path.exists():
        new_name = f"{original_stem}_{counter}{suffix}"
        destination_path = destination_dir / new_name
        counter += 1
    
    # 6. Move the File
    try:
        shutil.move(str(source_path), str(destination_path))
        msg = f"MOVE_FILE: Moved '{source_path.name}' -> '{destination_path.relative_to(downloads_dir)}'"
        print(msg)
        write_log(msg)
    except Exception as e:
        msg = f"ERROR: Failed to move '{filename}': {e}"
        print(msg)
        write_log(msg)