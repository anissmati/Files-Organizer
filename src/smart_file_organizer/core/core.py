from pathlib import Path
from smart_file_organizer.classifier import classify
from smart_file_organizer.organizer import organize


def handle_downloads():
    """Loop through files in the Downloads folder and organize them by type."""
    downloads_dir = Path.home() / "Downloads"

    if not downloads_dir.exists():
        print(f"Downloads directory not found: {downloads_dir}")
        return

    for file_path in downloads_dir.iterdir():
        if file_path.is_file():
            file_class = classify(file_path.name)
            organize(file_path.name, file_class)