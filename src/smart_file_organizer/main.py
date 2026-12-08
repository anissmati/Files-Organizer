#!/usr/bin/env python3
"""
Smart File Organizer - Main entry point
"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

def main():
    from smart_file_organizer.ui import FileOrganizerApp
    app = FileOrganizerApp()
    app.mainloop()


if __name__ == "__main__":
    main()