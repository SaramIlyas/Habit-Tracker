from analytics import (
    all_tracked_habits,
    habits_with_same_periodicity,
    longest_running_streak_overall,
    longest_running_streak_by_periodicity,
    get_longest_streak_for_habit,
)
from models import Habit


def test_all_tracked_habits_returns_copy():
    habits = [
        Habit(1, "A", "daily", "2026-01-01T00:00:00"),
        Habit(2, "B", "weekly", "2026-01-01T00:00:00"),
    ]

    result = all_tracked_habits(habits)

    assert result == habits
    assert result is not habits


def test_habits_with_same_periodicity_filters_daily():
    habits = [
        Habit(1, "Drink", "daily", ""),
        Habit(2, "Gym", "weekly", ""),
        Habit(3, "Read", "daily", ""),
    ]

    daily = habits_with_same_periodicity(habits, "daily")
    assert len(daily) == 2
    assert all(h.periodicity == "daily" for h in daily)


def test_get_longest_streak_for_habit():
    habit = Habit(1, "Daily", "daily", "")
    completions = [
        "2026-01-01T10:00:00",
        "2026-01-02T10:00:00",
        "2026-01-03T10:00:00",
    ]

    assert get_longest_streak_for_habit(habit, completions) == 3


def test_longest_running_streak_overall():
    habits = [
        Habit(1, "A", "daily", ""),
        Habit(2, "B", "daily", ""),
    ]

    completions = {
        1: ["2026-01-01T10:00:00", "2026-01-02T10:00:00"],
        2: ["2026-01-01T10:00:00"],
    }

    assert longest_running_streak_overall(habits, lambda i: completions[i]) == 2


def test_longest_running_streak_by_periodicity():
    habits = [
        Habit(1, "Daily A", "daily", ""),
        Habit(2, "Weekly B", "weekly", ""),
    ]

    completions = {
        1: ["2026-01-01T10:00:00", "2026-01-02T10:00:00"],
        2: ["2026-01-05T10:00:00", "2026-01-12T10:00:00"],
    }

    assert longest_running_streak_by_periodicity(habits, lambda i: completions[i], "weekly") == 2
