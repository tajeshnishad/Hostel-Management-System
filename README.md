# Hostel Management System

A relational database-backed Hostel Management System built in Python and SQLite (`sqlite3`) for managing room inventory, student bed allocation, monthly fee balances, and maintenance workflows.

## Architecture
- **`database.py`:** SQLite schema setup (`rooms`, `students`, `complaints`) with foreign-key integrity constraints.
- **`manager.py`:** Business logic layer handling room capacity checks, student onboarding/checkout, fee ledger updates, and maintenance ticket resolution.
- **`main.py`:** Interactive CLI dashboard with formatted tabular reports and automatic sample data initialization.

## How to Run
```bash
python3 main.py
