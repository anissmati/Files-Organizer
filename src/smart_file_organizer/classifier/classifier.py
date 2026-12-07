import os

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp', '.svg', '.ico', '.heic'}
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.flv', '.wmv', '.webm', '.mpeg', '.mpg', '.m4v'}
AUDIO_EXTS = {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a', '.wma'}
CODE_EXTS = {'.py', '.js', '.java', '.c', '.cpp', '.cxx', '.h', '.hpp', '.go', '.ts', '.html', '.css', '.php', '.rb', '.swift', '.sql', '.bash', '.sh', '.json', '.xml', '.yaml', '.yml', '.jsx', '.tsx', '.rs', '.kt'}
PDF_EXTS = {'.pdf'}
DOCUMENT_EXTS = {'.txt', '.doc', '.docx', '.rtf', '.md', '.odt', '.xls', '.xlsx', '.csv', '.ppt', '.pptx', '.epub'}
INSTALLER_EXTS = {'.exe', '.msi', '.dmg', '.deb', '.rpm', '.pkg', '.apk', '.appx', '.iso'}
ARCHIVE_EXTS = {'.zip', '.tar', '.gz', '.rar', '.7z', '.bz2', '.xz', '.tgz'}


def classify(filename: str) -> str:

    ext = os.path.splitext(filename.lower())[1]

    if ext in IMAGE_EXTS:
        return "image"
    if ext in VIDEO_EXTS:
        return "video"
    if ext in AUDIO_EXTS:
        return "audio"
    if ext in CODE_EXTS:
        return "code"
    if ext in PDF_EXTS:
        return "pdf"
    if ext in DOCUMENT_EXTS:
        return "document"
    if ext in INSTALLER_EXTS:
        return "installer"
    if ext in ARCHIVE_EXTS:
        return "archive"
    return "unknown"