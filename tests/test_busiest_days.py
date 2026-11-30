
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking
from analytics import get_busiest_days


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

    booking1 = create_booking(
        db, user_id, resource_id,
        "2026-12-01 09:00",
        "2026-12-01 10:00"
    )

    create_booking(
        db, user_id, resource_id,
        "2026-12-01 11:00",
        "2026-12-01 12:00"
    )

    create_booking(
        db, user_id, resource_id,
        "2026-12-02 14:00",
        "2026-12-02 15:00"
    )

    return booking1


def test_busiest_days(db, sample_bookings):
    results = get_busiest_days(db)

    assert len(results) == 2

    assert results[0] == {
        "booking_date": "2026-12-01",
        "booking_count": 2
    }

    assert results[1] == {
        "booking_date": "2026-12-02",
        "booking_count": 1
    }


def test_busiest_days_excludes_cancelled(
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

    results = get_busiest_days(db)

    assert results == [
        {
            "booking_date": "2026-12-01",
            "booking_count": 1
        },
        {
            "booking_date": "2026-12-02",
            "booking_count": 1
        }
    ]


def test_busiest_days_empty_database(db):
    results = get_busiest_days(db)

    assert results == []
