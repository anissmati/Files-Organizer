---
name: user_role
description: User wants file organization functionality for Downloads folder
metadata:
  type: user
---

User requested a `handle_downloads` function that loops through Downloads folder files, uses `classify()` from classifier to determine file type, and uses `organize()` from organizer.py to move files to appropriate folders.

The function was implemented in `src/smart_file_organizer/core/core.py` and works correctly - it iterates through files, classifies them by extension, and moves them to category folders (image, video, audio, code, pdf, document, installer, archive, unknown).

Memory saved to track the user's intent and the implementation approach.