import sqlite3
from pathlib import Path
from typing import List

DATABASE_FILE = Path(__file__).with_name("habits.db")


class DatabaseManager:
    def __init__(self, db_path: Path = DATABASE_FILE):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        """Creates required tables if they do not exist yet."""
        cur = self.conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            periodicity TEXT NOT NULL CHECK (periodicity IN ('daily', 'weekly')),
            created_at TEXT NOT NULL
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS completions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_id INTEGER NOT NULL,
            completed_at TEXT NOT NULL
        );
        """)

        self.conn.commit()

    def insert_habit(self, name: str, periodicity: str, created_at: str) -> int:
        """Insert a new habit and return its generated id."""
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO habits (name, periodicity, created_at) VALUES (?, ?, ?);",
            (name, periodicity, created_at),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def fetch_habits(self) -> List[sqlite3.Row]:
        """Returns all habits."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM habits ORDER BY id;")
        return list(cur.fetchall())

    def delete_habit(self, habit_id: int):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM completions WHERE habit_id = ?;", (habit_id,))
        cur.execute("DELETE FROM habits WHERE id = ?;", (habit_id,))
        self.conn.commit()

    def log_completion(self, habit_id: int, completed_at: str):
        """Insert a completion event (check-off) for a habit."""
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO completions (habit_id, completed_at) VALUES (?, ?);",
            (habit_id, completed_at),
        )
        self.conn.commit()

    def fetch_completions(self, habit_id: int) -> List[sqlite3.Row]:
        """Returns all completion events for a habit ordered by timestamp."""
        cur = self.conn.cursor()
        cur.execute(
            "SELECT completed_at FROM completions WHERE habit_id = ? ORDER BY completed_at;",
            (habit_id,),
        )
        return list(cur.fetchall())

    def habit_exists(self, habit_id: int) -> bool:
        """Checks whether a habit exists."""
        cur = self.conn.cursor()
        cur.execute("SELECT 1 FROM habits WHERE id = ?;", (habit_id,))
        return cur.fetchone() is not None

    def update_habit(
            self,
            habit_id: int,
            name: str | None = None,
            periodicity: str | None = None,
    ) -> bool:
        if name is None and periodicity is None:
            return False

        fields = []
        params = []

        if name is not None:
            fields.append("name = ?")
            params.append(name)

        if periodicity is not None:
            fields.append("periodicity = ?")
            params.append(periodicity)

        params.append(habit_id)

        cur = self.conn.cursor()
        cur.execute(
            f"UPDATE habits SET {', '.join(fields)} WHERE id = ?",
            params,
        )
        self.conn.commit()
        return cur.rowcount > 0

    def close(self):
        """Closes the database connection."""
        self.conn.close()
