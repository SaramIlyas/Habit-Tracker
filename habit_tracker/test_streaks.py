import pytest
from pathlib import Path
from tempfile import TemporaryDirectory

from analytics import longest_streak_for_given_habit, get_longest_streak_for_habit
from db import DatabaseManager
from models import HabitTracker
from fixtures import load_fixtures


# Pure streak tests


def test_daily_streak_consecutive_days():
    completions = [
        "2026-01-01T10:00:00",
        "2026-01-02T10:00:00",
        "2026-01-03T10:00:00",
    ]
    assert longest_streak_for_given_habit("daily", completions) == 3


def test_weekly_streak_consecutive_weeks():
    completions = [
        "2026-01-05T10:00:00",
        "2026-01-12T10:00:00",
        "2026-01-19T10:00:00",
    ]
    assert longest_streak_for_given_habit("weekly", completions) == 3


# Fixture (DB safe)


@pytest.fixture
def tracker():
    tmp = TemporaryDirectory()
    db_path = Path(tmp.name) / "test.db"
    tracker = HabitTracker(db=DatabaseManager(db_path=db_path))
    yield tracker
    tracker.close()
    tmp.cleanup()


# (Create, Read, Update, Delete tests)

def test_create_edit_delete_complete(tracker):
    habit_id = tracker.create_habit("Drink Water", "daily")

    tracker.complete_habit(habit_id)
    assert len(tracker.get_completions(habit_id)) == 1

    tracker.edit_habit(habit_id, name="Drink More Water")
    assert tracker.get_habit(habit_id).name == "Drink More Water"

    tracker.delete_habit(habit_id)
    assert tracker.get_habit(habit_id) is None


def test_edit_invalid_periodicity_raises(tracker):
    habit_id = tracker.create_habit("Test", "daily")
    with pytest.raises(ValueError):
        tracker.edit_habit(habit_id, periodicity="monthly")


def test_delete_non_existing_raises(tracker):
    with pytest.raises(ValueError):
        tracker.delete_habit(999)


# Fixtures data test


def test_fixtures_weekly_streak_is_4(tracker):
    load_fixtures(tracker)

    weekly = [h for h in tracker.list_habits() if h.periodicity == "weekly"]
    assert weekly

    completions = tracker.get_completions(weekly[0].id)
    assert get_longest_streak_for_habit(weekly[0], completions) == 4
