import sqlite3
from database import HostelDatabase


class HostelManager:
    def __init__(self, db_name="hostel.db"):
        self.db = HostelDatabase(db_name)

    def add_room(self, room_number, block, capacity, monthly_fee):
        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO rooms (room_number, block, capacity, monthly_fee)
                    VALUES (?, ?, ?, ?);
                    """,
                    (room_number.strip().upper(), block.strip().upper(), capacity, monthly_fee),
                )
            return True, f"Room {room_number.upper()} added to Block {block.upper()}."
        except sqlite3.IntegrityError:
            return False, f"Room {room_number.upper()} already exists."

    def get_room_occupancy(self, room_number):
        room_number = room_number.strip().upper()
        with self.db.connect() as conn:
            room = conn.execute(
                "SELECT capacity FROM rooms WHERE room_number = ?;",
                (room_number,),
            ).fetchone()
            if not room:
                return None, None
            occupied = conn.execute(
                "SELECT COUNT(*) AS count FROM students WHERE room_number = ?;",
                (room_number,),
            ).fetchone()["count"]
            return occupied, room["capacity"]

    def allocate_student(self, student_id, name, phone, room_number, initial_fee=0.0):
        room_number = room_number.strip().upper()
        student_id = student_id.strip().upper()
        occupied, capacity = self.get_room_occupancy(room_number)

        if capacity is None:
            return False, f"Room {room_number} does not exist."
        if occupied >= capacity:
            return False, f"Room {room_number} is full ({occupied}/{capacity})."

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO students (student_id, name, phone, room_number, fee_paid)
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    (student_id, name.strip().title(), phone.strip(), room_number, initial_fee),
                )
            return True, f"{name.title()} allocated to Room {room_number}."
        except sqlite3.IntegrityError:
            return False, f"Student ID {student_id} is already registered."

    def record_fee_payment(self, student_id, amount):
        if amount <= 0:
            return False, "Payment amount must be greater than zero."
        student_id = student_id.strip().upper()
        with self.db.connect() as conn:
            student = conn.execute(
                "SELECT name, fee_paid FROM students WHERE student_id = ?;",
                (student_id,),
            ).fetchone()
            if not student:
                return False, f"Student ID {student_id} not found."
            new_total = student["fee_paid"] + amount
            conn.execute(
                "UPDATE students SET fee_paid = ? WHERE student_id = ?;",
                (new_total, student_id),
            )
            return True, f"Updated {student['name']}'s total paid fee to INR {new_total:.2f}."

    def vacate_student(self, student_id):
        student_id = student_id.strip().upper()
        with self.db.connect() as conn:
            student = conn.execute(
                "SELECT name, room_number FROM students WHERE student_id = ?;",
                (student_id,),
            ).fetchone()
            if not student:
                return False, f"Student ID {student_id} not found."
            conn.execute("DELETE FROM complaints WHERE student_id = ?;", (student_id,))
            conn.execute("DELETE FROM students WHERE student_id = ?;", (student_id,))
            return True, f"{student['name']} vacated from Room {student['room_number']}."

    def log_complaint(self, student_id, issue):
        student_id = student_id.strip().upper()
        with self.db.connect() as conn:
            student = conn.execute(
                "SELECT room_number FROM students WHERE student_id = ?;",
                (student_id,),
            ).fetchone()
            if not student:
                return False, f"Student ID {student_id} not found."
            conn.execute(
                """
                INSERT INTO complaints (student_id, room_number, issue)
                VALUES (?, ?, ?);
                """,
                (student_id, student["room_number"], issue.strip()),
            )
            return True, f"Complaint logged for Room {student['room_number']}."

    def resolve_complaint(self, complaint_id):
        with self.db.connect() as conn:
            cursor = conn.execute(
                "UPDATE complaints SET status = 'Resolved' WHERE complaint_id = ?;",
                (complaint_id,),
            )
            if cursor.rowcount == 0:
                return False, f"Complaint #{complaint_id} not found."
            return True, f"Complaint #{complaint_id} marked as Resolved."

    def list_rooms(self):
        with self.db.connect() as conn:
            return conn.execute(
                """
                SELECT r.room_number, r.block, r.capacity, r.monthly_fee,
                       COUNT(s.student_id) AS occupied
                FROM rooms r
                LEFT JOIN students s ON r.room_number = s.room_number
                GROUP BY r.room_number
                ORDER BY r.block, r.room_number;
                """
            ).fetchall()

    def list_students(self):
        with self.db.connect() as conn:
            return conn.execute(
                """
                SELECT s.student_id, s.name, s.phone, s.room_number,
                       s.fee_paid, (r.monthly_fee - s.fee_paid) AS balance_due
                FROM students s
                JOIN rooms r ON s.room_number = r.room_number
                ORDER BY s.room_number, s.name;
                """
            ).fetchall()

    def list_complaints(self):
        with self.db.connect() as conn:
            return conn.execute(
                """
                SELECT c.complaint_id, c.room_number, s.name AS student_name,
                       c.issue, c.status
                FROM complaints c
                JOIN students s ON c.student_id = s.student_id
                ORDER BY c.status DESC, c.complaint_id;
                """
            ).fetchall()