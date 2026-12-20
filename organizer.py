
from pathlib import Path
import shutil

from file_categories import get_category


def get_unique_path(destination):
    """Avoid overwriting files with the same name."""

    if not destination.exists():
        return destination

    parent = destination.parent
    stem = destination.stem
    suffix = destination.suffix

    counter = 1

    while True:
        new_path = parent / f"{stem}_{counter}{suffix}"

        if not new_path.exists():
            return new_path

        counter += 1


def scan_files(folder):
    """Create an organization preview."""

    folder = Path(folder)
    results = []

    for file_path in folder.iterdir():

        if not file_path.is_file():
            continue

        category = get_category(file_path.name)

        # Skip files already in their correct category folder.
        if file_path.parent.name == category:
            continue

        results.append({
            "source": str(file_path),
            "category": category
        })

    return results


def organize_files(folder):
    """Move files into category folders."""

    folder = Path(folder)
    files = scan_files(folder)

    moved_files = []

    for item in files:

        source = Path(item["source"])
        category = item["category"]

        destination_folder = folder / category
        destination_folder.mkdir(exist_ok=True)

        destination = destination_folder / source.name
        destination = get_unique_path(destination)

        try:
            shutil.move(str(source), str(destination))

            moved_files.append({
                "source": str(source),
                "destination": str(destination)
            })

        except OSError as error:
            print(f"Could not move {source.name}: {error}")

    return moved_files
