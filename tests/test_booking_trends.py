
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking
from analytics import get_booking_trends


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

    dates = [
        "2026-10-01",
        "2026-11-05",
        "2026-11-12",
        "2026-12-03"
    ]

    for date in dates:
        booking_id = create_booking(
            db,
            user_id,
            resource_id,
            f"{date} 10:00",
            f"{date} 11:00"
        )
        booking_ids.append(booking_id)

    return booking_ids


def test_booking_trends(db, sample_bookings):
    results = get_booking_trends(db)

    assert results == [
        {
            "month": "2026-10",
            "booking_count": 1
        },
        {
            "month": "2026-11",
            "booking_count": 2
        },
        {
            "month": "2026-12",
            "booking_count": 1
        }
    ]


def test_trends_excludes_cancelled(
    db, sample_bookings
):
    cancelled_id = sample_bookings[1]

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
        (cancelled_id,)
    )

    db.commit()

    results = get_booking_trends(db)

    assert results == [
        {
            "month": "2026-10",
            "booking_count": 1
        },
        {
            "month": "2026-11",
            "booking_count": 1
        },
        {
            "month": "2026-12",
            "booking_count": 1
        }
    ]


def test_trends_empty_database(db):
    assert get_booking_trends(db) == []


def test_trends_all_cancelled(db, sample_bookings):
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

    assert get_booking_trends(db) == []
