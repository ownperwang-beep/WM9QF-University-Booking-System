
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking
from analytics import get_busiest_hours


@pytest.fixture
def db():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )

    yield connection
    connection.close()


@pytest.fixture
def sample_bookings(db):
    user_id = create_user(
        db,
        "Alice Smith",
        "alice@warwick.ac.uk",
        "Student"
    )

    room_id = create_resource(
        db,
        "Study Room A",
        "Study Room",
        "Library",
        6
    )

    lab_id = create_resource(
        db,
        "Computer Lab B",
        "Computer Lab",
        "Engineering",
        30
    )

    booking1 = create_booking(
        db, user_id, room_id,
        "2026-12-01 09:00",
        "2026-12-01 11:00"
    )

    create_booking(
        db, user_id, lab_id,
        "2026-12-01 10:00",
        "2026-12-01 12:00"
    )

    create_booking(
        db, user_id, room_id,
        "2026-12-02 10:30",
        "2026-12-02 11:30"
    )

    return booking1


def test_busiest_hours(db, sample_bookings):
    results = get_busiest_hours(db)

    assert results == [
        {"hour": "10:00", "booking_count": 3},
        {"hour": "09:00", "booking_count": 1},
        {"hour": "11:00", "booking_count": 2}
    ] or results == [
        {"hour": "10:00", "booking_count": 3},
        {"hour": "11:00", "booking_count": 2},
        {"hour": "09:00", "booking_count": 1}
    ]


def test_busiest_hours_excludes_cancelled(
    db, sample_bookings
):
    booking_id = sample_bookings

    db.execute(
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
    db.commit()

    results = get_busiest_hours(db)

    counts = {
        item["hour"]: item["booking_count"]
        for item in results
    }

    assert counts["10:00"] == 2
    assert counts["11:00"] == 2
    assert "09:00" not in counts


def test_busiest_hours_empty_database(db):
    assert get_busiest_hours(db) == []
