# Smart File Organizer

Smart File Organizer provides a Tkinter desktop interface and a command-line interface for categorizing files, finding duplicates, tracking operations in SQLite, and undoing the latest operation.

## Run the desktop app

```powers
python main.py
```

## Command-line usage

```powers
python main.py organize "C:\Downloads"
python main.py organize "C:\Downloads" --output "C:\Sorted" --copy --recursive
python main.py duplicates "C:\Downloads"
python main.py undo
```
