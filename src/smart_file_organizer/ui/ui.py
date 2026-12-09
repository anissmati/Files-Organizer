import customtkinter as ctk
from pathlib import Path
from datetime import datetime
from smart_file_organizer.core import handle_downloads
from smart_file_organizer.organizer import organize
from smart_file_organizer.database import directory_history
from tkinter import filedialog
import os


# Custom color theme for white background with black text
class WhiteTheme:
    BG_PRIMARY = "#FFFFFF"
    BG_SECONDARY = "#F5F5F5"
    BG_CARD = "#FFFFFF"
    BG_HOVER = "#EEEEEE"
    TEXT_PRIMARY = "#000000"
    TEXT_SECONDARY = "#999999"
    TEXT_MUTED = "#CCCCCC"
    BORDER = "#E0E0E0"
    SHADOW = "#000000"

    # Action colors
    ADDED = "#2E7D32"      # Green
    DELETED = "#C62828"    # Red
    MOVED = "#1565C0"      # Blue
    ERROR = "#BF360C"      # Orange-red


class FileOrganizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart File Organizer")
        self.geometry("1000x600")
        self.minsize(800, 500)

        # Configure appearance - force light mode with custom colors
        ctk.set_appearance_mode("Light")
        self._set_custom_colors()

        # Create main frame with white background
        main_frame = ctk.CTkFrame(self, fg_color=WhiteTheme.BG_PRIMARY, border_width=0)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Header
        header_frame = ctk.CTkFrame(main_frame, fg_color=WhiteTheme.BG_PRIMARY, border_width=0)
        header_frame.pack(fill="x", pady=(0, 10))

        self.title_label = ctk.CTkLabel(
            header_frame,
            text="Smart File Organizer",
            font=("Segoe UI", 18, "bold"),
            text_color=WhiteTheme.TEXT_PRIMARY
        )
        self.title_label.pack(side="left", padx=(0, 10))

        # Page indicator
        self.page_indicator = ctk.CTkLabel(
            header_frame,
            text="Home",
            font=("Segoe UI", 12),
            text_color=WhiteTheme.TEXT_SECONDARY
        )
        self.page_indicator.pack(side="right", padx=(0, 10))

        # Divider line under header
        divider = ctk.CTkFrame(main_frame, height=1, fg_color=WhiteTheme.BORDER)
        divider.pack(fill="x", pady=(0, 10))

        # Main content area
        self.content_frame = ctk.CTkFrame(main_frame, fg_color=WhiteTheme.BG_PRIMARY, border_width=0)
        self.content_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Create left and right frames
        self.left_frame = self._create_card_frame(self.content_frame)
        self.left_frame.pack(side="left", fill="y", padx=(0, 10), ipadx=10, ipady=10)

        self.right_frame = self._create_card_frame(self.content_frame)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0), ipadx=10, ipady=10)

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
            text_color=WhiteTheme.TEXT_SECONDARY,
            anchor="w",
            justify="left"
        )
        self.status_bar.pack(fill="x", side="bottom", pady=(0, 10))

        self.update_status("Ready")

    def _set_custom_colors(self):
        """Apply custom white theme colors"""
        # Override default theme colors
        self._fg_color = WhiteTheme.BG_PRIMARY
        self.configure(fg_color=WhiteTheme.BG_PRIMARY)

    def _create_card_frame(self, parent, **kwargs):
        """Create a card-style frame with shadow effect"""
        defaults = {
            "fg_color": WhiteTheme.BG_CARD,
            "border_width": 1,
            "border_color": WhiteTheme.BORDER,
            "corner_radius": 8,
        }
        defaults.update(kwargs)
        frame = ctk.CTkFrame(parent, **defaults)
        return frame

    def _create_change_card(self, parent, timestamp, action_type, message):
        """Create a horizontal card for a file change"""
        # Main card frame
        card = self._create_card_frame(parent)
        card.pack(fill="x", padx=5, pady=4)

        # Inner content frame with padding
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=12, pady=8)

        # Top row: timestamp (light grey)
        timestamp_label = ctk.CTkLabel(
            content,
            text=timestamp,
            font=("Segoe UI", 8),
            text_color=WhiteTheme.TEXT_SECONDARY
        )
        timestamp_label.pack(anchor="w")

        # Bottom row: action badge + message
        bottom_frame = ctk.CTkFrame(content, fg_color="transparent")
        bottom_frame.pack(fill="x", pady=(4, 0))

        # Action badge
        action_colors = {
            "added": WhiteTheme.ADDED,
            "deleted": WhiteTheme.DELETED,
            "move": WhiteTheme.MOVED,
            "error": WhiteTheme.ERROR
        }
        action_text = {
            "added": "Added",
            "deleted": "Deleted",
            "move": "Moved",
            "error": "Error"
        }

        action_color = action_colors.get(action_type, WhiteTheme.TEXT_PRIMARY)
        action_label_text = action_text.get(action_type, action_type.capitalize())

        badge = ctk.CTkLabel(
            bottom_frame,
            text=f"  {action_label_text}  ",
            font=("Segoe UI", 9, "bold"),
            text_color="white",
            fg_color=action_color,
            corner_radius=4
        )
        badge.pack(side="left")

        # Message
        msg_label = ctk.CTkLabel(
            bottom_frame,
            text=message,
            font=("Segoe UI", 9),
            text_color=WhiteTheme.TEXT_PRIMARY,
            anchor="w"
        )
        msg_label.pack(side="left", padx=(8, 0), fill="x", expand=True)

        return card

    def create_left_panel(self):
        # Folder selector
        selector_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        selector_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            selector_frame,
            text="Folder:",
            font=("Segoe UI", 11),
            text_color=WhiteTheme.TEXT_PRIMARY
        ).pack(side="left")

        self.folder_var = ctk.StringVar(value=self.current_folder)
        self.folder_entry = ctk.CTkEntry(
            selector_frame,
            textvariable=self.folder_var,
            state="readonly",
            fg_color=WhiteTheme.BG_SECONDARY,
            border_color=WhiteTheme.BORDER,
            text_color=WhiteTheme.TEXT_PRIMARY,
            placeholder_text_color=WhiteTheme.TEXT_MUTED,
            corner_radius=6,
            height=32
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(8, 8))

        browse_button = ctk.CTkButton(
            selector_frame,
            text="Browse",
            command=self.browse_folder,
            fg_color=WhiteTheme.BG_SECONDARY,
            hover_color=WhiteTheme.BG_HOVER,
            text_color=WhiteTheme.TEXT_PRIMARY,
            border_color=WhiteTheme.BORDER,
            border_width=1,
            corner_radius=6,
            height=32,
            font=("Segoe UI", 10)
        )
        browse_button.pack(side="left")

        # Folder contents area
        self.contents_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.contents_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            self.contents_frame,
            text="Folder Contents:",
            font=("Segoe UI", 12, "bold"),
            text_color=WhiteTheme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))

        self.contents_listbox = ctk.CTkScrollableFrame(
            self.contents_frame,
            fg_color="transparent",
            border_width=0
        )
        self.contents_listbox.pack(fill="both", expand=True)

        # Create a content frame inside the scrollable frame
        self.contents_content = ctk.CTkFrame(self.contents_listbox, fg_color="transparent")
        self.contents_content.pack(fill="both", expand=True)

        # Refresh contents button
        refresh_button = ctk.CTkButton(
            self.contents_frame,
            text="Refresh",
            command=self.refresh_contents,
            fg_color=WhiteTheme.BG_SECONDARY,
            hover_color=WhiteTheme.BG_HOVER,
            text_color=WhiteTheme.TEXT_PRIMARY,
            border_color=WhiteTheme.BORDER,
            border_width=1,
            corner_radius=6,
            height=30,
            font=("Segoe UI", 9),
            width=80
        )
        refresh_button.pack(anchor="se", pady=(8, 0))

    def create_right_panel(self):
        # Changes log area
        self.changes_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.changes_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            self.changes_frame,
            text="Recent Changes:",
            font=("Segoe UI", 12, "bold"),
            text_color=WhiteTheme.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))

        self.changes_listbox = ctk.CTkScrollableFrame(
            self.changes_frame,
            fg_color="transparent",
            border_width=0
        )
        self.changes_listbox.pack(fill="both", expand=True)

        # Create a content frame inside the scrollable frame
        self.changes_content = ctk.CTkFrame(self.changes_listbox, fg_color="transparent")
        self.changes_content.pack(fill="both", expand=True)

        # Organize button
        self.organize_button = ctk.CTkButton(
            self.right_frame,
            text="Organize",
            command=self.run_organize,
            fg_color=WhiteTheme.ADDED,
            hover_color="#1B5E20",
            text_color="white",
            font=("Segoe UI", 12, "bold"),
            corner_radius=8,
            height=44
        )
        self.organize_button.pack(pady=(16, 8), fill="x")

        # Status indicator
        self.status_indicator = ctk.CTkLabel(
            self.right_frame,
            text="",
            font=("Segoe UI", 9),
            text_color=WhiteTheme.TEXT_SECONDARY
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
                font=("Segoe UI", 10),
                text_color=WhiteTheme.DELETED
            ).pack(anchor="w", pady=10)
            return

        files = sorted([f for f in folder_path.iterdir() if f.is_file()], key=lambda x: x.name)
        file_names = [f.name for f in files]

        # Check for changes since last visit
        changes = directory_history.get_changes(str(folder_path), file_names)
        if changes["added"] or changes["deleted"]:
            for added_file in changes["added"]:
                self.log_change(f"{added_file}", "added")
            for deleted_file in changes["deleted"]:
                self.log_change(f"{deleted_file}", "deleted")

        # Record current state
        directory_history.record_state(str(folder_path), file_names)

        if not files:
            ctk.CTkLabel(
                self.contents_content,
                text="No files found",
                font=("Segoe UI", 10),
                text_color=WhiteTheme.TEXT_SECONDARY
            ).pack(anchor="w", pady=10)
            return

        for file in files:
            file_card = self._create_card_frame(self.contents_content)
            file_card.pack(fill="x", pady=2)

            file_info = ctk.CTkFrame(file_card, fg_color="transparent")
            file_info.pack(fill="x", padx=12, pady=8)

            ctk.CTkLabel(
                file_info,
                text=file.name,
                font=("Segoe UI", 10),
                text_color=WhiteTheme.TEXT_PRIMARY,
                anchor="w"
            ).pack(side="left")

            size_kb = file.stat().st_size // 1024
            ctk.CTkLabel(
                file_info,
                text=f"{size_kb} KB",
                font=("Segoe UI", 9),
                text_color=WhiteTheme.TEXT_SECONDARY,
                anchor="e"
            ).pack(side="right")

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
                    change_msg = f"{file_path.name} → {file_class}/"
                    self.log_change(change_msg, "move")

                except Exception as e:
                    self.update_status(f"Error organizing {file_path.name}: {str(e)}")
                    self.log_change(f"{file_path.name} - {str(e)}", "error")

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
        """Update the changes listbox with card-style entries"""
        # Clear existing content from the content frame
        for child in self.changes_content.winfo_children():
            child.destroy()

        for change in reversed(self.file_changes[-20:]):  # Show last 20 changes
            self._create_change_card(
                self.changes_content,
                change['timestamp'],
                change['action'],
                change['message']
            )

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