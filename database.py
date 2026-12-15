import sqlite3


class HostelDatabase:
    def __init__(self, db_name="hostel.db"):
        self.db_name = db_name
        self.create_tables()

    def connect(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def create_tables(self):
        with self.connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS rooms (
                    room_number TEXT PRIMARY KEY,
                    block TEXT NOT NULL,
                    capacity INTEGER NOT NULL CHECK (capacity > 0),
                    monthly_fee REAL NOT NULL CHECK (monthly_fee >= 0)
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    room_number TEXT NOT NULL,
                    fee_paid REAL NOT NULL DEFAULT 0,
                    FOREIGN KEY (room_number) REFERENCES rooms (room_number)
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS complaints (
                    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    room_number TEXT NOT NULL,
                    issue TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Open',
                    FOREIGN KEY (student_id) REFERENCES students (student_id),
                    FOREIGN KEY (room_number) REFERENCES rooms (room_number)
                );
                """
            )