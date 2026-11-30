
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import (
    create_booking,
    get_booking,
    update_booking,
    BookingConflictError
)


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
        db, "Alice Smith",
        "alice@warwick.ac.uk", "Student"
    )

    resource_id = create_resource(
        db, "Study Room A",
        "Study Room",
        "Library Floor 2", 6
    )

    booking_id = create_booking(
        db, user_id, resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    return user_id, resource_id, booking_id


def test_update_booking(db, sample_data):
    _, _, booking_id = sample_data

    result = update_booking(
        db,
        booking_id,
        "2026-12-01 12:00",
        "2026-12-01 13:00"
    )

    booking = get_booking(db, booking_id)

    assert result is True
    assert booking["start_time"] == "2026-12-01 12:00"
    assert booking["end_time"] == "2026-12-01 13:00"


def test_update_booking_conflict(db, sample_data):
    user_id, resource_id, booking_id = sample_data

    create_booking(
        db, user_id, resource_id,
        "2026-12-01 14:00",
        "2026-12-01 15:00"
    )

    with pytest.raises(BookingConflictError):
        update_booking(
            db,
            booking_id,
            "2026-12-01 14:30",
            "2026-12-01 15:30"
        )


def test_update_booking_invalid_time(db, sample_data):
    _, _, booking_id = sample_data

    with pytest.raises(ValueError):
        update_booking(
            db,
            booking_id,
            "2026-12-01 16:00",
            "2026-12-01 15:00"
        )


def test_update_nonexistent_booking(db):
    result = update_booking(
        db,
        99999,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    assert result is False

