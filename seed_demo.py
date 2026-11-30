
import sqlite3
from pathlib import Path

from database import create_user, create_resource
from booking_service import create_booking


DB_PATH = Path(__file__).resolve().parent / "university_booking.db"


def seed_demo_data():
    if not DB_PATH.exists():
        print("Database not found. Run database.py first.")
        return

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        # Avoid modifying an existing populated database.
        existing = connection.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM users),
                (SELECT COUNT(*) FROM resources),
                (SELECT COUNT(*) FROM bookings)
            """
        ).fetchone()

        if any(existing):
            print(
                "Database already contains data. "
                "Demo import skipped to protect existing records."
            )
            return

        # Create demonstration users.
        alice = create_user(
            connection, "Alice Smith",
            "alice@warwick.ac.uk", "Student"
        )

        bob = create_user(
            connection, "Bob Jones",
            "bob@warwick.ac.uk", "Student"
        )

        charlie = create_user(
            connection, "Charlie Brown",
            "charlie@warwick.ac.uk", "Staff"
        )

        # Create demonstration resources.
        room_a = create_resource(
            connection, "Study Room A",
            "Study Room", "Library Floor 2", 6
        )

        room_b = create_resource(
            connection, "Study Room B",
            "Study Room", "Library Floor 3", 8
        )

        lab = create_resource(
            connection, "Computer Lab C",
            "Computer Lab", "Engineering Building", 30
        )

        equipment = create_resource(
            connection, "3D Printer",
            "Specialist Equipment", "Engineering Lab", 1
        )

        # Sample bookings across different months.
        booking_data = [
            (alice, room_a, "2026-10-05 09:00", "2026-10-05 11:00"),
            (bob, room_b, "2026-10-06 14:00", "2026-10-06 16:00"),
            (alice, room_a, "2026-11-03 10:00", "2026-11-03 12:00"),
            (bob, lab, "2026-11-03 10:00", "2026-11-03 13:00"),
            (charlie, equipment, "2026-11-04 09:00", "2026-11-04 11:00"),
            (alice, room_a, "2026-11-05 09:00", "2026-11-05 10:00"),
            (bob, room_b, "2026-11-05 14:00", "2026-11-05 16:00"),
            (charlie, lab, "2026-12-01 09:00", "2026-12-01 11:00"),
            (alice, room_a, "2026-12-01 10:00", "2026-12-01 12:00"),
            (bob, room_b, "2026-12-02 14:00", "2026-12-02 16:00"),
            (alice, equipment, "2026-12-03 09:00", "2026-12-03 10:00"),
            (charlie, room_a, "2026-12-04 09:00", "2026-12-04 11:00"),
        ]

        booking_ids = []

        for user_id, resource_id, start, end in booking_data:
            booking_id = create_booking(
                connection, user_id, resource_id, start, end
            )
            booking_ids.append(booking_id)

        # Mark some bookings as confirmed or cancelled.
        for booking_id in booking_ids[:5]:
            connection.execute(
                """
                UPDATE bookings
                SET status_id = (
                    SELECT status_id
                    FROM booking_statuses
                    WHERE status_name = 'Confirmed'
                )
                WHERE booking_id = ?
                """,
                (booking_id,)
            )

        for booking_id in (booking_ids[6], booking_ids[10]):
            connection.execute(
                """
                UPDATE bookings
                SET status_id = (
                    SELECT status_id
                    FROM booking_statuses
                    WHERE status_name = 'Cancelled'
                )
                WHERE booking_id = ?
                """,
                (booking_id,)
            )

        connection.commit()

        print("Demo data created successfully!")
        print("Users: 3")
        print("Resources: 4")
        print("Bookings: 12")
        print("Cancelled bookings: 2")

    except (sqlite3.Error, ValueError) as error:
        connection.rollback()
        print(f"Demo data creation failed: {error}")
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    seed_demo_data()
