from __future__ import annotations
from datetime import datetime, date
from typing import List, Sequence, Set, Tuple, Callable
from models import Habit

# Helper Functions


def _parse_iso(ts: str) -> datetime:
    """Parse an ISO timestamp into a datetime."""
    return datetime.fromisoformat(ts)


def _date_from_timestamp(ts: str) -> date:
    """Convert ISO timestamp string to a date (YYYY-MM-DD)."""
    return _parse_iso(ts).date()


def _week_key_from_date(d: date) -> Tuple[int, int]:
    """
    Convert a date to an ISO week key (year, week_number).
    """
    iso = d.isocalendar()  # (iso_year, iso_week, iso_weekday)
    return iso[0], iso[1]


def _longest_consecutive(sorted_keys: Sequence) -> int:
    """
    Computes the longest run of consecutive, comparable period keys.
    The input must already be prepared so adjacency can be checked directly.
    Weekly periods are excluded and handled separately.
    """
    if not sorted_keys:
        return 0

    # For, dates we can check +1 day adjacency
    longest = 1
    current = 1

    for prev, nxt in zip(sorted_keys, sorted_keys[1:]):
        if isinstance(prev, date) and isinstance(nxt, date):
            is_consecutive = (nxt.toordinal() == prev.toordinal() + 1)
        else:
            # Fallback: not used in our final streak functions
            is_consecutive = False

        if is_consecutive:
            current += 1
            longest = max(longest, current)
        else:
            current = 1

    return longest


# Required analytics functions

def all_tracked_habits(habits: List[Habit]) -> List[Habit]:
    """Returns all tracked habits."""
    return list(habits)


def habits_with_same_periodicity(habits: List[Habit], periodicity: str) -> List[Habit]:
    """Return habits filtered by periodicity ('daily' or 'weekly')."""
    p = periodicity.strip().lower()
    return [h for h in habits if h.periodicity == p]


def longest_streak_for_given_habit(periodicity: str, completion_timestamps: List[str]) -> int:
    """
    Computes the longest streak for any one habit from completion events.
    - For daily: at least one completion per day
    - For weekly: at least one completion per week
    """
    p = periodicity.strip().lower()
    if p not in {"daily", "weekly"}:
        raise ValueError("Periodicity must be 'daily' or 'weekly'.")

    if not completion_timestamps:
        return 0

    if p == "daily":
        unique_days: Set[date] = {_date_from_timestamp(ts) for ts in completion_timestamps}
        days_sorted = sorted(unique_days)
        return _longest_consecutive(days_sorted)

    # weekly
    # Convert each completion to an ISO (year, week) key
    week_keys: Set[Tuple[int, int]] = {_week_key_from_date(_date_from_timestamp(ts)) for ts in completion_timestamps}
    weeks_sorted = sorted(week_keys)

    # Convert (year, week) into a single increasing value to detect consecutive weeks.
    # Year boundaries are handled explicitly to ensure correct adjacency checks.
    longest = 1
    current = 1

    def next_week(y: int, w: int) -> Tuple[int, int]:
        # Advance one ISO week: approximates by using date from iso calendar
        # Monday of (y,w,1) then adds 7 days
        monday = date.fromisocalendar(y, w, 1)
        nxt = monday.toordinal() + 7
        nxt_date = date.fromordinal(nxt)
        return _week_key_from_date(nxt_date)

    for (py, pw), (ny, nw) in zip(weeks_sorted, weeks_sorted[1:]):
        if (ny, nw) == next_week(py, pw):
            current += 1
            longest = max(longest, current)
        else:
            current = 1

    return longest


def longest_running_streak_overall(
    habits: List[Habit],
    completions_lookup: Callable[[int], List[str]],
) -> int:
    """
    Returns the longest streak across all habits.
    """
    if not habits:
        return 0

    streaks = [
        longest_streak_for_given_habit(h.periodicity, completions_lookup(h.id))
        for h in habits
    ]
    return max(streaks) if streaks else 0


def get_longest_streak_for_habit(
    habit: Habit,
    completion_timestamps: List[str],
) -> int:
    """Return the longest streak for a given habit."""
    return longest_streak_for_given_habit(habit.periodicity, completion_timestamps)


def longest_running_streak_by_periodicity(
    habits: List[Habit],
    completions_lookup: Callable[[int], List[str]],
    periodicity: str,
) -> int:
    filtered = habits_with_same_periodicity(habits, periodicity)
    return longest_running_streak_overall(filtered, completions_lookup)
