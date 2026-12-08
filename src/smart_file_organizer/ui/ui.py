import customtkinter as ctk
from pathlib import Path
from datetime import datetime
from smart_file_organizer.core import handle_downloads
from smart_file_organizer.organizer import organize
from smart_file_organizer.database import directory_history
from tkinter import filedialog
import os

class FileOrganizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart File Organizer")
        self.geometry("1000x600")
        self.minsize(800, 500)

        # Configure appearance
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        # Create main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Header
        header_frame = ctk.CTkFrame(main_frame)
        header_frame.pack(fill="x", pady=(0, 10))

        self.title_label = ctk.CTkLabel(
            header_frame,
            text="Smart File Organizer",
            font=("Segoe UI", 16, "bold")
        )
        self.title_label.pack(side="left", padx=(0, 10))

        # Page indicator
        self.page_indicator = ctk.CTkLabel(
            header_frame,
            text="Home",
            font=("Segoe UI", 12)
        )
        self.page_indicator.pack(side="right", padx=(0, 10))

        # Main content area
        self.content_frame = ctk.CTkFrame(main_frame)
        self.content_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Create left and right frames
        self.left_frame = ctk.CTkFrame(self.content_frame)
        self.left_frame.pack(side="left", fill="y", padx=(0, 10))

        self.right_frame = ctk.CTkFrame(self.content_frame)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        # Initialize folder history
        self.folder_history = []
        self.current_folder = str(Path.home() / "Downloads")

        # Initialize file change history
        self.file_changes = []  # List of (action, file, timestamp)

        # Initialize left panel
        self.create_left_panel()

        # Create right panel
        self.create_right_panel()

        # Status bar
        self.status_var = ctk.StringVar()
        self.status_bar = ctk.CTkLabel(
            self,
            textvariable=self.status_var,
            font=("Segoe UI", 9),
            anchor="w",
            justify="left"
        )
        self.status_bar.pack(fill="x", side="bottom", pady=(0, 10))

        self.update_status("Ready")

    def create_left_panel(self):
        # Folder selector
        selector_frame = ctk.CTkFrame(self.left_frame)
        selector_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(selector_frame, text="Folder:").pack(side="left")

        self.folder_var = ctk.StringVar(value=self.current_folder)
        self.folder_entry = ctk.CTkEntry(
            selector_frame,
            textvariable=self.folder_var,
            state="readonly"
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))

        browse_button = ctk.CTkButton(
            selector_frame,
            text="Browse",
            command=self.browse_folder
        )
        browse_button.pack(side="left", padx=5)

        # Folder contents area
        self.contents_frame = ctk.CTkFrame(self.left_frame)
        self.contents_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        ctk.CTkLabel(self.contents_frame, text="Folder Contents:").pack(anchor="w")

        self.contents_listbox = ctk.CTkScrollableFrame(
            self.contents_frame,
            fg_color="transparent"
        )
        self.contents_listbox.pack(fill="both", expand=True, pady=5, padx=5)

        # Create a content frame inside the scrollable frame
        self.contents_content = ctk.CTkFrame(self.contents_listbox, fg_color="transparent")
        self.contents_content.pack(fill="both", expand=True)

        # Refresh contents button
        refresh_button = ctk.CTkButton(
            self.contents_frame,
            text="Refresh",
            command=self.refresh_contents
        )
        refresh_button.pack(anchor="se", padx=5, pady=5)

    def create_right_panel(self):
        # Changes log area
        self.changes_frame = ctk.CTkFrame(self.right_frame)
        self.changes_frame.pack(fill="both", expand=True, pady=10, padx=10)

        ctk.CTkLabel(self.changes_frame, text="Recent Changes:").pack(anchor="w")

        self.changes_listbox = ctk.CTkScrollableFrame(
            self.changes_frame,
            fg_color="transparent"
        )
        self.changes_listbox.pack(fill="both", expand=True, pady=5)

        # Create a content frame inside the scrollable frame
        self.changes_content = ctk.CTkFrame(self.changes_listbox, fg_color="transparent")
        self.changes_content.pack(fill="both", expand=True)

        # Organize button
        self.organize_button = ctk.CTkButton(
            self.right_frame,
            text="Organize",
            command=self.run_organize,
            fg_color="green",
            font=("Segoe UI", 12, "bold")
        )
        self.organize_button.pack(pady=10)

        # Status indicator
        self.status_indicator = ctk.CTkLabel(
            self.right_frame,
            text="",
            font=("Segoe UI", 9)
        )
        self.status_indicator.pack(anchor="w")

    def browse_folder(self):
        folder_path = filedialog.askdirectory(
            initialdir=self.current_folder,
            title="Select Folder"
        )
        if folder_path:
            self.folder_var.set(folder_path)
            self.current_folder = folder_path
            self.folder_history.append(folder_path)
            self.update_status(f"Folder changed to: {folder_path}")
            self.refresh_contents()

    def refresh_contents(self):
        # Clear existing content from the content frame
        for child in self.contents_content.winfo_children():
            child.destroy()

        folder_path = Path(self.folder_var.get())
        if not folder_path.exists():
            ctk.CTkLabel(
                self.contents_content,
                text="Folder not found",
                text_color="red"
            ).pack(anchor="w")
            return

        files = sorted([f for f in folder_path.iterdir() if f.is_file()], key=lambda x: x.name)
        file_names = [f.name for f in files]

        # Check for changes since last visit
        changes = directory_history.get_changes(str(folder_path), file_names)
        if changes["added"] or changes["deleted"]:
            for added_file in changes["added"]:
                self.log_change(f"ADDED: {added_file}", "added")
            for deleted_file in changes["deleted"]:
                self.log_change(f"DELETED: {deleted_file}", "deleted")

        # Record current state
        directory_history.record_state(str(folder_path), file_names)

        if not files:
            ctk.CTkLabel(
                self.contents_content,
                text="No files found",
                text_color="gray"
            ).pack(anchor="w")
            return

        for file in files:
            ctk.CTkLabel(
                self.contents_content,
                text=f"{file.name} ({file.stat().st_size // 1024} KB)",
                anchor="w"
            ).pack(anchor="w", pady=2)

    def run_organize(self):
        self.update_status("Organizing...")
        self.organize_button.configure(state="disabled")

        # Run the organization in a separate thread to avoid blocking UI
        import threading
        thread = threading.Thread(target=self.organize_files)
        thread.daemon = True
        thread.start()

    def organize_files(self):
        try:
            # Get folder path from entry or use Downloads default
            folder_path = Path(self.folder_var.get())
            if not folder_path.exists():
                self.update_status("Folder not found")
                self.organize_button.configure(state="normal")
                return

            # Get all files in the folder
            files = [f for f in folder_path.iterdir() if f.is_file()]

            if not files:
                self.update_status("No files to organize")
                self.organize_button.configure(state="normal")
                return

            # Process each file
            for file_path in files:
                try:
                    # Classify the file
                    file_class = self.classify_file(file_path.name)

                    # Organize the file
                    organize(file_path.name, file_class, folder_path)

                    # Log the change
                    change_msg = f"MOVED: {file_path.name} -> {file_class}/"
                    self.log_change(change_msg, "move")

                except Exception as e:
                    self.update_status(f"Error organizing {file_path.name}: {str(e)}")
                    self.log_change(f"ERROR: {file_path.name} - {str(e)}", "error")

            self.update_status("Organization complete")
            self.update_file_changes()

        except Exception as e:
            self.update_status(f"Error: {str(e)}")
        finally:
            self.organize_button.configure(state="normal")

    def classify_file(self, filename):
        """Classify a file based on its extension"""
        from smart_file_organizer.classifier import classify
        return classify(filename)

    def log_change(self, message, action_type):
        """Log a file change with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.file_changes.append({
            "timestamp": timestamp,
            "action": action_type,
            "message": message
        })
        self.update_changes_list()

    def update_changes_list(self):
        """Update the changes listbox"""
        # Clear existing content from the content frame
        for child in self.changes_content.winfo_children():
            child.destroy()

        for change in reversed(self.file_changes[-5:]):  # Show last 5 changes
            ctk.CTkLabel(
                self.changes_content,
                text=f"[{change['timestamp']}] {change['action'].upper()}: {change['message']}",
                anchor="w",
                text_color="blue" if change['action'] == 'move' else "red" if change['action'] == 'error' else "green"
            ).pack(anchor="w", pady=2)

    def update_status(self, message):
        """Update the status bar"""
        self.status_var.set(message)
        self.update_idletasks()

    def update_file_changes(self):
        """Update file changes based on current state"""
        # This would be extended to monitor actual file changes
        # For now, we'll just show a placeholder
        pass

if __name__ == "__main__":
    app = FileOrganizerApp()
    app.mainloop()