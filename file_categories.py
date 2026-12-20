
FILE_CATEGORIES = {
    "Images": [
        ".jpg", ".jpeg", ".png", ".gif",
        ".bmp", ".webp", ".svg", ".tiff"
    ],

    "PDFs": [
        ".pdf"
    ],

    "Documents": [
        ".doc", ".docx", ".txt", ".rtf",
        ".odt"
    ],

    "Spreadsheets": [
        ".xls", ".xlsx", ".csv", ".ods"
    ],

    "Presentations": [
        ".ppt", ".pptx", ".odp"
    ],

    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov",
        ".wmv", ".webm"
    ],

    "Audio": [
        ".mp3", ".wav", ".aac", ".flac",
        ".m4a", ".ogg"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz"
    ],

    "Programs": [
        ".exe", ".msi", ".bat", ".cmd"
    ]
}


def get_category(filename):
    extension = filename.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if any(extension.endswith(ext) for ext in extensions):
            return category

    return "Others"
