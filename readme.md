# Habit Tracker (OOFPP Portfolio Project)

A command-line habit tracker built with Python.  
The application supports daily and weekly habits, logs completion events, and computes streak-based analytics.

This project was developed as part of the course  
**Object-Oriented and Functional Programming with Python (DLBDSOOFPP01)**  
at IU – International University of Applied Sciences.

---

## Features

- Create, list, edit, complete, and delete habits
- Support for **daily** and **weekly** habits
- Analytics:
  - List all tracked habits
  - Filter habits by periodicity
  - Longest streak across all habits
  - Longest streak for a specific habit
- SQLite persistence
- Predefined fixtures with **5 habits** and **4 weeks of time-series data**
- Unit tests using pytest

---
## Usage

#### Show available commands
![Show available commands](/Images/img_1.png)

---

#### Create a habit
![Create a habit](/Images/img_2.png)

---

#### Complete a habit
![Complete a habit](/Images/img_3.png)

--- 

#### Edit a habit
![Edit a habit](/Images/img_4.png)

--- 

#### Delete a habit
![Delete a habit](/Images/img_5.png)

--- 

## Analytics
#### List all habits
![List all habits](/Images/img_6.png)

--- 

#### Filter by periodicity
![Filter by periodicity](/Images/img_7.png)

--- 

#### Longest streaks
![Longest streaks](/Images/img_8.png)

--- 

## Fixtures
#### Load predefined habits and completion data (used for demos and testing):
![List all habits](/Images/img_9.png)

### Fixtures include:
3 daily habits
2 weekly habits
28 days of daily tracking
4 weeks of weekly tracking

--- 

### Design Decisions

* SQLite was chosen for persistence because it is lightweight and requires no external setup.
* Streaks are calculated dynamically from completion events rather than stored, ensuring correctness.
* Daily and weekly habits are handled separately to respect their different periodicities.
* The CLI is implemented with Click to provide a clean and user-friendly command interface.
* Analytics logic is kept separate from persistence and CLI code to maintain modularity.

---

## Analytics Overview

* Daily habits require at least one completion per calendar day
* Weekly habits require at least one completion per ISO calendar week
* Streaks reset automatically when a required period is missed
* Weekly streaks correctly handle year boundaries using ISO calendar logic


---

## Testing Strategy

* Unit tests are written using pytest and cover:
* Streak calculations for daily and weekly habits
* All analytics module functions
* Habit creation, editing, deletion, and completion
* Validation of 4 weeks of predefined fixture data

---

## Pytest
![pytest](/Images/img_10.png)

