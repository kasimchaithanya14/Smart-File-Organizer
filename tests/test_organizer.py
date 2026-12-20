import tempfile
import unittest
from pathlib import Path

from database import Database
from organizer import FileOrganizer


class OrganizerTests(unittest.TestCase):
    def test_database_initializes_operations_table(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            database = Database(Path(temp_dir) / "test.db")
            with database.connect() as connection:
                table = connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='operations'"
                ).fetchone()
            self.assertIsNotNone(table)

    def test_move_duplicates_and_undo(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            (root / "b.txt").write_text("hello", encoding="utf-8")

            organizer = FileOrganizer(root / "test.db")
            result = organizer.organize(root)
            self.assertEqual(result["moved"], 2)
            self.assertEqual(len(organizer.find_duplicates(root)), 1)
            self.assertEqual(organizer.undo_latest(), 2)
            self.assertTrue((root / "a.txt").exists())
            self.assertTrue((root / "b.txt").exists())

    def test_copy_does_not_remove_source_on_undo(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "photo.jpg"
            source.write_bytes(b"image")

            organizer = FileOrganizer(root / "test.db")
            result = organizer.organize(root, copy=True)
            self.assertEqual(result["moved"], 1)
            self.assertTrue(source.exists())
            self.assertEqual(organizer.undo_latest(), 1)
            self.assertTrue(source.exists())


if __name__ == "__main__":
    unittest.main()
