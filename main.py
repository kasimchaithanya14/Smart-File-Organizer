
import customtkinter as ctk
import tkinter as tk

from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import shutil
from PIL import Image

from organizer import scan_files, organize_files, get_unique_path
from duplicate_finder import find_duplicates

from database import (
    initialize_database,
    add_history,
    get_history,
    get_record,
    mark_undone
)

BASE_DIR = Path(__file__).resolve().parent
IMAGE_PATH = BASE_DIR / "profile-avatar.png"


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class FileOrganizerApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Smart File Organizer")
        self.geometry("1100x700")
        self.minsize(850, 550)

        initialize_database()

        self.selected_folder = str(
            Path.home() / "Downloads"
        )

        self.create_interface()
        self.refresh_dashboard()

    def create_interface(self):

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="SMART ORGANIZER",
            font=("Arial", 19, "bold")
        ).pack(pady=30)

        if IMAGE_PATH.exists():
            with Image.open(IMAGE_PATH) as image:
                self.profile_image = ctk.CTkImage(
                    light_image=image.copy(),
                    dark_image=image.copy(),
                    size=(110, 110)
                )
            ctk.CTkLabel(
                self.sidebar,
                text="",
                image=self.profile_image
            ).pack(pady=(0, 20))

        self.create_sidebar_button(
            "Dashboard", self.show_dashboard
        )

        self.create_sidebar_button(
            "Organize Files", self.show_organize
        )

        self.create_sidebar_button(
            "Duplicate Finder", self.show_duplicates
        )

        self.create_sidebar_button(
            "Modification History", self.show_history
        )

        # Main content
        self.content = ctk.CTkFrame(
            self,
            corner_radius=0
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()

    def create_sidebar_button(self, text, command):

        ctk.CTkButton(
            self.sidebar,
            text=text,
            command=command,
            height=42,
            anchor="w"
        ).pack(fill="x", padx=15, pady=7)

    def clear_content(self):

        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, description):

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Arial", 28, "bold")
        ).pack(anchor="w", padx=30, pady=(25, 5))

        ctk.CTkLabel(
            self.content,
            text=description,
            text_color="gray"
        ).pack(anchor="w", padx=30, pady=(0, 20))

    def show_dashboard(self):

        self.refresh_dashboard()

    def refresh_dashboard(self):

        records = get_history()

        total = len(records)
        active = sum(1 for r in records if not r[4])

        self.clear_content()

        self.heading(
            "Dashboard",
            "Welcome to Smart File Organizer"
        )

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        cards.pack(fill="x", padx=25)

        for title, value in [
            ("Total Movements", total),
            ("Files Currently Organized", active)
        ]:

            card = ctk.CTkFrame(cards, corner_radius=12)
            card.pack(
                side="left",
                fill="x",
                expand=True,
                padx=8,
                pady=10
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14)
            ).pack(pady=(20, 5))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 30, "bold")
            ).pack(pady=(0, 20))

        ctk.CTkLabel(
            self.content,
            text="Selected Folder",
            font=("Arial", 16, "bold")
        ).pack(anchor="w", padx=35, pady=(30, 5))

        ctk.CTkLabel(
            self.content,
            text=self.selected_folder,
            wraplength=700
        ).pack(anchor="w", padx=35)

        ctk.CTkButton(
            self.content,
            text="Choose Folder",
            command=self.choose_folder
        ).pack(anchor="w", padx=35, pady=20)

    def choose_folder(self):

        folder = filedialog.askdirectory(
            initialdir=self.selected_folder
        )

        if folder:
            self.selected_folder = folder
            self.refresh_dashboard()

    def show_organize(self):

        self.clear_content()

        self.heading(
            "Organize Files",
            "Automatically sort files into categories"
        )

        ctk.CTkLabel(
            self.content,
            text=self.selected_folder,
            wraplength=700
        ).pack(padx=30, anchor="w")

        ctk.CTkButton(
            self.content,
            text="Choose Folder",
            command=self.choose_folder
        ).pack(padx=30, anchor="w", pady=10)

        ctk.CTkButton(
            self.content,
            text="Preview Files",
            command=self.preview_files,
            height=42
        ).pack(padx=30, anchor="w", pady=10)

        self.preview_box = ctk.CTkTextbox(
            self.content,
            height=300
        )

        self.preview_box.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        ctk.CTkButton(
            self.content,
            text="Organize Now",
            command=self.run_organizer,
            fg_color="green",
            height=42
        ).pack(padx=30, pady=15, anchor="w")

    def preview_files(self):

        files = scan_files(self.selected_folder)

        self.preview_box.delete("1.0", "end")

        if not files:
            self.preview_box.insert(
                "end",
                "No files need organizing."
            )
            return

        self.preview_box.insert(
            "end",
            f"Found {len(files)} files:\n\n"
        )

        for item in files:

            self.preview_box.insert(
                "end",
                f"{Path(item['source']).name}"
                f"  -->  {item['category']}\n"
            )

    def run_organizer(self):

        files = scan_files(self.selected_folder)

        if not files:
            messagebox.showinfo(
                "Smart Organizer",
                "No files need organizing."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Organization",
            f"Move {len(files)} files into category folders?"
        )

        if not confirm:
            return

        moved = organize_files(self.selected_folder)

        for item in moved:
            add_history(
                item["source"],
                item["destination"]
            )

        self.preview_box.delete("1.0", "end")

        self.preview_box.insert(
            "end",
            f"Successfully organized {len(moved)} files."
        )

        messagebox.showinfo(
            "Completed",
            f"Organized {len(moved)} files successfully!"
        )

        self.refresh_dashboard()

    def show_duplicates(self):

        self.clear_content()

        self.heading(
            "Duplicate Finder",
            "Find identical files using SHA-256"
        )

        ctk.CTkButton(
            self.content,
            text="Choose Folder",
            command=self.choose_folder
        ).pack(anchor="w", padx=30, pady=5)

        ctk.CTkButton(
            self.content,
            text="Scan for Duplicates",
            command=self.scan_duplicates,
            height=42
        ).pack(anchor="w", padx=30, pady=10)

        self.duplicate_box = ctk.CTkTextbox(
            self.content,
            height=400
        )

        self.duplicate_box.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

    def scan_duplicates(self):

        self.duplicate_box.delete("1.0", "end")

        self.duplicate_box.insert(
            "end",
            "Scanning files... Please wait.\n"
        )

        self.update_idletasks()

        duplicates = find_duplicates(
            self.selected_folder
        )

        self.duplicate_box.delete("1.0", "end")

        if not duplicates:
            self.duplicate_box.insert(
                "end",
                "No duplicate files found."
            )
            return

        self.duplicate_box.insert(
            "end",
            f"Found {len(duplicates)} duplicate groups.\n"
            "Review these files manually:\n\n"
        )

        for index, group in enumerate(duplicates, 1):

            self.duplicate_box.insert(
                "end",
                f"GROUP {index}\n"
            )

            for file in group["files"]:
                self.duplicate_box.insert(
                    "end",
                    f"  {file}\n"
                )

            self.duplicate_box.insert("end", "\n")

    def show_history(self):

        self.clear_content()

        self.heading(
            "Modification History",
            "View and undo file movements"
        )

        columns = (
            "ID",
            "Original File",
            "New Location",
            "Status"
        )

        tree = ttk.Treeview(
            self.content,
            columns=columns,
            show="headings",
            height=15
        )

        for col in columns:
            tree.heading(col, text=col)

        tree.column("ID", width=45)
        tree.column("Original File", width=250)
        tree.column("New Location", width=350)
        tree.column("Status", width=100)

        tree.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        for record in get_history():

            status = "Undone" if record[4] else "Moved"

            tree.insert(
                "",
                "end",
                values=(
                    record[0],
                    record[1],
                    record[2],
                    status
                )
            )

        def undo_selected():

            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Select File",
                    "Please select a file movement first."
                )
                return

            record_id = int(
                tree.item(selected[0], "values")[0]
            )

            record = get_record(record_id)

            if not record or record[2]:
                messagebox.showinfo(
                    "Undo",
                    "This movement was already undone."
                )
                return

            original = Path(record[0])
            current = Path(record[1])

            if not current.exists():
                messagebox.showerror(
                    "Undo Failed",
                    "The organized file no longer exists."
                )
                return

            if not messagebox.askyesno(
                "Confirm Undo",
                "Restore this file to its original location?"
            ):
                return

            try:

                original.parent.mkdir(
                    parents=True,
                    exist_ok=True
                )

                destination = get_unique_path(original)

                shutil.move(
                    str(current),
                    str(destination)
                )

                mark_undone(record_id)

                messagebox.showinfo(
                    "Undo Successful",
                    f"File restored to:\n{destination}"
                )

                self.show_history()

            except OSError as error:

                messagebox.showerror(
                    "Undo Failed",
                    str(error)
                )

        ctk.CTkButton(
            self.content,
            text="Undo Selected Movement",
            command=undo_selected,
            fg_color="#B45309"
        ).pack(anchor="w", padx=25, pady=10)


if __name__ == "__main__":

    app = FileOrganizerApp()
    app.mainloop()
