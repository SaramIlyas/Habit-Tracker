from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
from db import DatabaseManager


@dataclass(frozen=True)
class Habit:
    """
    This represents a single habit.
    """
    id: int
    name: str
    periodicity: str  # daily or weekly
    created_at: str   # stored timestamp


class HabitTracker:
    """
    This coordinates user actions. It creates: list/delete/complete habits.
    It also uses DatabaseManager internally for persistence.
    """

    def __init__(self, db: Optional[DatabaseManager] = None):
        self.db = db if db is not None else DatabaseManager()

    def create_habit(self, name: str, periodicity: str) -> int:
        periodicity = periodicity.strip().lower()
        if periodicity not in {"daily", "weekly"}:
            raise ValueError("Periodicity must be 'daily' or 'weekly'.")

        created_at = datetime.now().isoformat(timespec="seconds")
        habit_id = self.db.insert_habit(name=name.strip(), periodicity=periodicity, created_at=created_at)
        return habit_id

    def list_habits(self) -> List[Habit]:
        rows = self.db.fetch_habits()
        return [
            Habit(
                id=int(r["id"]),
                name=str(r["name"]),
                periodicity=str(r["periodicity"]),
                created_at=str(r["created_at"]),
            )
            for r in rows
        ]

    def delete_habit(self, habit_id: int):
        if not self.db.habit_exists(habit_id):
            raise ValueError(f"Habit id={habit_id} does not exist.")
        self.db.delete_habit(habit_id)

    def complete_habit(self, habit_id: int):
        if not self.db.habit_exists(habit_id):
            raise ValueError(
                f"Habit id={habit_id} does not exist. Use 'list' to see valid IDs."
            )

        completed_at = datetime.now().isoformat(timespec="seconds")
        self.db.log_completion(habit_id=habit_id, completed_at=completed_at)

    def get_completions(self, habit_id: int) -> List[str]:
        """
        This returns a list of timestamps  when this habit was completed.
        This is the event log that we will use later for dynamic streak calculation.
        """
        rows = self.db.fetch_completions(habit_id)
        return [str(r["completed_at"]) for r in rows]

    def get_habit(self, habit_id: int) -> Optional[Habit]:
        habits = self.list_habits()
        return next((h for h in habits if h.id == habit_id), None)

    def edit_habit(
            self,
            habit_id: int,
            name: str | None = None,
            periodicity: str | None = None,
    ) -> bool:
        """
        Edit an existing habit. Returns True if updated, False otherwise.
        """
        if name is not None:
            name = name.strip()
            if not name:
                raise ValueError("Name cannot be empty.")

        if periodicity is not None:
            periodicity = periodicity.strip().lower()
            if periodicity not in {"daily", "weekly"}:
                raise ValueError("Periodicity must be 'daily' or 'weekly'.")

        return self.db.update_habit(
            habit_id=habit_id,
            name=name,
            periodicity=periodicity,
        )

    def close(self):
        self.db.close()
