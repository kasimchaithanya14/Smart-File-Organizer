
import sqlite3

DB_NAME = "organizer.db"


def connect():
    return sqlite3.connect(DB_NAME)


def initialize_database():

    connection = connect()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_path TEXT NOT NULL,
            new_path TEXT NOT NULL,
            action_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            undone INTEGER DEFAULT 0
        )
    """)

    connection.commit()
    connection.close()


def add_history(original_path, new_path):

    connection = connect()

    connection.execute(
        """
        INSERT INTO history (original_path, new_path)
        VALUES (?, ?)
        """,
        (original_path, new_path)
    )

    connection.commit()
    connection.close()


def get_history():

    connection = connect()

    cursor = connection.execute("""
        SELECT id, original_path, new_path, action_date, undone
        FROM history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records


def get_record(record_id):

    connection = connect()

    cursor = connection.execute(
        "SELECT original_path, new_path, undone FROM history WHERE id = ?",
        (record_id,)
    )

    record = cursor.fetchone()

    connection.close()

    return record


def mark_undone(record_id):

    connection = connect()

    connection.execute(
        "UPDATE history SET undone = 1 WHERE id = ?",
        (record_id,)
    )

    connection.commit()
    connection.close()
