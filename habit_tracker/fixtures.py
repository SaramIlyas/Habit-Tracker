from datetime import datetime, timedelta
from typing import List
from models import HabitTracker


# Generated 28 days of events for daily habits and 4 weekly events for weekly habits,
# which covers the requirement of 4 weeks of example tracking data.


def load_fixtures():
    """
    Loading predefined habits and 4 weeks of example completion data.
    This function is intended for demo/testing purposes.
    """

    tracker = HabitTracker()
    tracker.db.conn.execute("DELETE FROM completions;")
    tracker.db.conn.execute("DELETE FROM habits;")
    tracker.db.conn.execute("DELETE FROM sqlite_sequence WHERE name='habits';")
    tracker.db.conn.execute("DELETE FROM sqlite_sequence WHERE name='completions';")
    tracker.db.conn.commit()

    # Predefined habits
    habits = [
        ("Go for jogging", "daily"),
        ("Check your emails", "daily"),
        ("Practice programming", "daily"),
        ("Meal prep", "weekly"),
        ("Clean your apartment", "weekly"),
    ]

    habit_ids: List[int] = []

    for name, periodicity in habits:
        habit_id = tracker.create_habit(name, periodicity)
        habit_ids.append(habit_id)

    # Generating completion events
    now = datetime.now()

    for habit_id, (name, periodicity) in zip(habit_ids, habits):
        if periodicity == "daily":
            missed_days = {5, 12} if name == "Check your emails" else set()

            for i in range(28):
                if i in missed_days:
                    continue
                completed_at = (now - timedelta(days=i)).isoformat(timespec="seconds")
                tracker.db.log_completion(habit_id, completed_at)
        else:  # weekly
            # complete habit once per week for last 4 weeks
            for i in range(4):
                completed_at = (now - timedelta(weeks=i)).isoformat(timespec="seconds")
                tracker.db.log_completion(habit_id, completed_at)

    tracker.close()
