
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking, BookingConflictError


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
def sample_data(db):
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
        "Library Floor 2",
        6
    )

    return user_id, resource_id


def test_create_booking(db, sample_data):
    user_id, resource_id = sample_data

    booking_id = create_booking(
        db,
        user_id,
        resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    result = db.execute(
        """
        SELECT user_id, resource_id,
               start_time, end_time
        FROM bookings
        WHERE booking_id = ?
        """,
        (booking_id,)
    ).fetchone()

    assert result == (
        user_id,
        resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )


def test_overlapping_booking_rejected(db, sample_data):
    user_id, resource_id = sample_data

    create_booking(
        db, user_id, resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    with pytest.raises(BookingConflictError):
        create_booking(
            db, user_id, resource_id,
            "2026-12-01 10:30",
            "2026-12-01 11:30"
        )


def test_adjacent_booking_allowed(db, sample_data):
    user_id, resource_id = sample_data

    create_booking(
        db, user_id, resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    booking_id = create_booking(
        db, user_id, resource_id,
        "2026-12-01 11:00",
        "2026-12-01 12:00"
    )

    assert booking_id is not None


def test_invalid_time_rejected(db, sample_data):
    user_id, resource_id = sample_data

    with pytest.raises(ValueError):
        create_booking(
            db, user_id, resource_id,
            "2026-12-01 12:00",
            "2026-12-01 10:00"
        )


def test_unavailable_resource_rejected(db, sample_data):
    user_id, resource_id = sample_data

    db.execute(
        """
        UPDATE resources
        SET is_available = 0
        WHERE resource_id = ?
        """,
        (resource_id,)
    )

    with pytest.raises(ValueError):
        create_booking(
            db, user_id, resource_id,
            "2026-12-01 10:00",
            "2026-12-01 11:00"
        )
