
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking
from analytics import get_cancellation_summary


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

    resource_id = create_resource(
        db,
        "Study Room A",
        "Study Room",
        "Library",
        6
    )

    booking_ids = []

    for day in range(1, 5):
        booking_id = create_booking(
            db,
            user_id,
            resource_id,
            f"2026-12-{day:02d} 10:00",
            f"2026-12-{day:02d} 11:00"
        )
        booking_ids.append(booking_id)

    # Cancel the first booking.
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
        (booking_ids[0],)
    )
    db.commit()

    return booking_ids


def test_cancellation_summary(db, sample_bookings):
    result = get_cancellation_summary(db)

    assert result["total_bookings"] == 4
    assert result["cancelled_bookings"] == 1
    assert result["cancellation_rate"] == 25.0


def test_no_cancellations(db):
    user_id = create_user(
        db,
        "Bob Jones",
        "bob@warwick.ac.uk",
        "Student"
    )

    resource_id = create_resource(
        db,
        "Computer Lab B",
        "Computer Lab",
        "Engineering",
        30
    )

    create_booking(
        db,
        user_id,
        resource_id,
        "2026-12-05 14:00",
        "2026-12-05 15:00"
    )

    result = get_cancellation_summary(db)

    assert result["total_bookings"] == 1
    assert result["cancelled_bookings"] == 0
    assert result["cancellation_rate"] == 0.0


def test_empty_database(db):
    result = get_cancellation_summary(db)

    assert result == {
        "total_bookings": 0,
        "cancelled_bookings": 0,
        "cancellation_rate": 0.0
    }


def test_all_bookings_cancelled(db, sample_bookings):
    db.execute(
        """
        UPDATE bookings
        SET status_id = (
            SELECT status_id
            FROM booking_statuses
            WHERE status_name = 'Cancelled'
        )
        """
    )
    db.commit()

    result = get_cancellation_summary(db)

    assert result["total_bookings"] == 4
    assert result["cancelled_bookings"] == 4
    assert result["cancellation_rate"] == 100.0
