from datetime import datetime, timedelta
from typing import List, Optional
from models import HabitTracker


def load_fixtures(tracker: Optional[HabitTracker] = None) -> None:
    """
    Loading predefined habits and 4 weeks of example completion data.
    If a tracker is passed, fixtures are loaded into its database (used for tests).
    """
    created_here = tracker is None
    tracker = tracker or HabitTracker()

    tracker.db.conn.execute("DELETE FROM completions;")
    tracker.db.conn.execute("DELETE FROM habits;")
    tracker.db.conn.execute("DELETE FROM sqlite_sequence WHERE name='habits';")
    tracker.db.conn.execute("DELETE FROM sqlite_sequence WHERE name='completions';")
    tracker.db.conn.commit()

    habits = [
        ("Go for jogging", "daily"),
        ("Check your emails", "daily"),
        ("Practice programming", "daily"),
        ("Meal prep", "weekly"),
        ("Clean your apartment", "weekly"),
    ]

    habit_ids: List[int] = []
    for name, periodicity in habits:
        habit_ids.append(tracker.create_habit(name, periodicity))

    now = datetime.now()

    for habit_id, (name, periodicity) in zip(habit_ids, habits):
        if periodicity == "daily":
            missed_days = {5, 12} if name == "Check your emails" else set()
            for i in range(28):
                if i in missed_days:
                    continue
                completed_at = (now - timedelta(days=i)).isoformat(timespec="seconds")
                tracker.db.log_completion(habit_id, completed_at)
        else:
            for i in range(4):
                completed_at = (now - timedelta(weeks=i)).isoformat(timespec="seconds")
                tracker.db.log_completion(habit_id, completed_at)

    if created_here:
        tracker.close()
