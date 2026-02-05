import click
from analytics import get_longest_streak_for_habit
from models import HabitTracker
from fixtures import load_fixtures
from analytics import (
    all_tracked_habits,
    habits_with_same_periodicity,
    longest_running_streak_overall,
)

# CLI (Click)


@click.group()
def cli():
    """Habit Tracker CLI."""
    pass


@cli.command()
@click.argument("name")
@click.argument("periodicity", type=click.Choice(["daily", "weekly"], case_sensitive=False))
def add(name: str, periodicity: str):
    """Adding a new habit."""
    tracker = HabitTracker()
    habit_id = tracker.create_habit(name, periodicity)
    tracker.close()
    click.echo(f":> Habit created with id={habit_id}")


@cli.command(name="list")
def list_habits():
    """Listing all habits."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    tracker.close()

    if not habits:
        click.echo("No habits found.")
        return

    click.echo("Tracked habits:")
    for h in habits:
        click.echo(f"- id={h.id} | {h.name} | {h.periodicity} | created={h.created_at}")


@cli.command()
@click.argument("habit_id", type=int)
def complete(habit_id: int):
    """Marking a habit as completed now."""
    tracker = HabitTracker()
    tracker.complete_habit(habit_id)
    tracker.close()
    click.echo(f":> Completed habit id={habit_id}")


@cli.command()
@click.argument("habit_id", type=int)
def delete(habit_id: int) -> None:
    """Deletes a habit by id."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    exists = any(h.id == habit_id for h in habits)

    if not exists:
        tracker.close()
        raise click.ClickException(f"No habit found with id={habit_id}. Use 'python cli.py list'.")
    tracker.delete_habit(habit_id)
    tracker.close()
    click.echo(f">>> Deleted habit id={habit_id}")


@cli.group()
def analyze():
    """Analyzing habits and streaks."""
    pass


@analyze.command(name="habits")
def analyze_all_habits():
    """Returns a list of all currently tracked habits."""
    tracker = HabitTracker()
    habits = all_tracked_habits(tracker.list_habits())
    tracker.close()

    if not habits:
        click.echo("No habits found.")
        return

    click.echo("All tracked habits:")
    for h in habits:
        click.echo(f"- id={h.id} | {h.name} | {h.periodicity} | created={h.created_at}")


@analyze.command(name="daily")
def analyze_daily():
    """Show all daily habits."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    daily_habits = habits_with_same_periodicity(habits, "daily")
    tracker.close()

    if not daily_habits:
        click.echo("No daily habits found.")
        return

    click.echo("Daily habits:")
    for h in daily_habits:
        click.echo(f"- id={h.id} | {h.name} | created={h.created_at}")


@analyze.command(name="periodicity")
@click.argument("periodicity", type=click.Choice(["daily", "weekly"], case_sensitive=False))
def analyze_periodicity(periodicity: str):
    """Returns a list of all habits with the same periodicity."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    filtered = habits_with_same_periodicity(habits, periodicity)
    tracker.close()

    if not filtered:
        click.echo(f"No {periodicity} habits found.")
        return

    click.echo(f"{periodicity.capitalize()} habits:")
    for h in filtered:
        click.echo(f"- id={h.id} | {h.name} | created={h.created_at}")


@analyze.command(name="overall")
def analyze_overall() -> None:
    """Returns the longest run streak of all defined habits."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    longest = longest_running_streak_overall(habits, tracker.get_completions)
    tracker.close()
    click.echo(f"*> Longest streak overall: {longest}")


@analyze.command(name="habit")
@click.argument("habit_id", type=int)
def analyze_habit(habit_id: int) -> None:
    """Returns the longest run streak for a given habit."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    habit = next((h for h in habits if h.id == habit_id), None)

    if habit is None:
        tracker.close()
        raise click.ClickException(f"No habit found with id={habit_id}. Use 'python cli.py list'.")

    completions = tracker.get_completions(habit_id)
    streak = get_longest_streak_for_habit(habit, completions)
    tracker.close()

    click.echo(f">> Habit: {habit.name} ({habit.periodicity})")
    click.echo(f"*> Longest streak: {streak}")


@analyze.command(name="weekly")
def analyze_weekly():
    """Shows all weekly habits."""
    tracker = HabitTracker()
    habits = tracker.list_habits()
    weekly_habits = habits_with_same_periodicity(habits, "weekly")
    tracker.close()

    if not weekly_habits:
        click.echo("No weekly habits found.")
        return

    click.echo("Weekly habits:")
    for h in weekly_habits:
        click.echo(f"- id={h.id} | {h.name} | created={h.created_at}")


@cli.command(name="load-fixtures")
def load_fixtures_cmd():
    """Loading predefined habits and 4 weeks of example data."""
    load_fixtures()
    click.echo(":> Fixtures loaded (5 habits, 4 weeks of data).")


@cli.command()
@click.argument("habit_id", type=int)
@click.option("--name", default=None, help="New habit name")
@click.option("--periodicity", default=None, type=click.Choice(["daily", "weekly"]), help="New periodicity")
def edit(habit_id: int, name: str | None, periodicity: str | None):
    """Edit an existing habit (name and/or periodicity)."""
    tracker = HabitTracker()

    try:
        updated = tracker.edit_habit(habit_id, name=name, periodicity=periodicity)
    except ValueError as e:
        click.echo(f"Error: {e}")
        return

    if updated:
        click.echo("Habit updated successfully.")
    else:
        click.echo("No changes made (habit not found or no options given).")


if __name__ == "__main__":
    cli()
