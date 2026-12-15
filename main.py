"""CLI entry point for the Hostel Management System."""
from manager import HostelManager


def seed_sample_data(manager):
    """Pre-loads sample rooms and residents if the database is empty."""
    if manager.list_rooms():
        return
    manager.add_room("A101", "A", 2, 6500)
    manager.add_room("A102", "A", 2, 6500)
    manager.add_room("B201", "B", 3, 5500)
    manager.allocate_student("STU001", "Rahul Sharma", "9876543210", "A101", 6500)
    manager.allocate_student("STU002", "Amit Verma", "9876543211", "A101", 4000)
    manager.allocate_student("STU003", "Karan Patel", "9876543212", "B201", 5500)
    manager.log_complaint("STU002", "Ceiling fan regulator not working")


def print_rooms(rooms):
    print("\n--- ROOM INVENTORY ---")
    print(f"{'Room':<8} {'Block':<7} {'Occupancy':<12} {'Monthly Fee (INR)':<18}")
    print("-" * 48)
    for r in rooms:
        occ = f"{r['occupied']}/{r['capacity']}"
        print(f"{r['room_number']:<8} {r['block']:<7} {occ:<12} {r['monthly_fee']:<18.2f}")


def print_students(students):
    print("\n--- RESIDENT ROSTER & FEE STATUS ---")
    print(f"{'ID':<9} {'Name':<18} {'Room':<7} {'Paid (INR)':<12} {'Due (INR)':<12}")
    print("-" * 62)
    for s in students:
        print(
            f"{s['student_id']:<9} {s['name']:<18} {s['room_number']:<7} "
            f"{s['fee_paid']:<12.2f} {s['balance_due']:<12.2f}"
        )


def print_complaints(complaints):
    print("\n--- MAINTENANCE TICKETS ---")
    print(f"{'Ticket':<8} {'Room':<7} {'Student':<16} {'Status':<10} {'Issue'}")
    print("-" * 68)
    for c in complaints:
        print(
            f"#{c['complaint_id']:<7} {c['room_number']:<7} {c['student_name']:<16} "
            f"{c['status']:<10} {c['issue']}"
        )


def main():
    manager = HostelManager()
    seed_sample_data(manager)

    menu = """
========================================
       HOSTEL MANAGEMENT SYSTEM
========================================
1. View All Rooms & Occupancy
2. Add New Room
3. Allocate Student to Room
4. View Resident Roster & Fee Balances
5. Record Student Fee Payment
6. Vacate Student
7. Log Maintenance Complaint
8. View / Resolve Maintenance Complaints
0. Exit
========================================
"""
    while True:
        print(menu)
        choice = input("Select an option: ").strip()

        if choice == "1":
            print_rooms(manager.list_rooms())
        elif choice == "2":
            room = input("Room Number (e.g., B202): ")
            block = input("Block (e.g., B): ")
            cap = int(input("Bed Capacity: "))
            fee = float(input("Monthly Fee (INR): "))
            _, msg = manager.add_room(room, block, cap, fee)
            print(msg)
        elif choice == "3":
            sid = input("Student ID (e.g., STU004): ")
            name = input("Full Name: ")
            phone = input("Phone Number: ")
            room = input("Target Room Number: ")
            paid = float(input("Initial Fee Paid (INR): "))
            _, msg = manager.allocate_student(sid, name, phone, room, paid)
            print(msg)
        elif choice == "4":
            print_students(manager.list_students())
        elif choice == "5":
            sid = input("Student ID: ")
            amt = float(input("Payment Amount (INR): "))
            _, msg = manager.record_fee_payment(sid, amt)
            print(msg)
        elif choice == "6":
            sid = input("Student ID to vacate: ")
            _, msg = manager.vacate_student(sid)
            print(msg)
        elif choice == "7":
            sid = input("Student ID: ")
            issue = input("Describe maintenance issue: ")
            _, msg = manager.log_complaint(sid, issue)
            print(msg)
        elif choice == "8":
            print_complaints(manager.list_complaints())
            ticket = input("\nEnter Ticket # to resolve (or press Enter to skip): ").strip()
            if ticket.isdigit():
                _, msg = manager.resolve_complaint(int(ticket))
                print(msg)
        elif choice == "0":
            print("Exiting Hostel Management System.")
            break
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()