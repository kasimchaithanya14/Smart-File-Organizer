
from pathlib import Path
import hashlib


def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def find_duplicates(folder):

    folder = Path(folder)

    hash_groups = {}

    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        try:
            file_hash = calculate_hash(file_path)

            hash_groups.setdefault(file_hash, []).append(
                str(file_path)
            )

        except OSError as error:
            print(f"Cannot read {file_path}: {error}")

    duplicates = []

    for file_hash, files in hash_groups.items():

        if len(files) > 1:

            duplicates.append({
                "hash": file_hash,
                "files": files
            })

    return duplicates
