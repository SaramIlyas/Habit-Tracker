# Habit Tracker (OOFPP Portfolio)

A command-line habit tracker built with Python. It supports daily and weekly habits, logs completion events, and computes streak analytics.

## Features
- Add, list, complete, and delete habits (Click CLI)
- Analytics (functional style):
  - list all tracked habits
  - filter habits by periodicity
  - longest streak overall
  - longest streak for a given habit
- SQLite persistence
- Fixtures: 5 habits + 4 weeks of demo time-series data
- Unit tests with pytest

## Setup
```bash
python -m venv .venv
source .venv/Scripts/activate  # Git Bash (Windows)
pip install -r requirements.txt
