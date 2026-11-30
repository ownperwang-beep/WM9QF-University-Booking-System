
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking, get_booking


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
def booking_data(db):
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

    booking_id = create_booking(
        db,
        user_id,
        resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    return booking_id, user_id, resource_id


def test_get_booking(db, booking_data):
    booking_id, user_id, resource_id = booking_data

    result = get_booking(db, booking_id)

    assert result is not None
    assert result["booking_id"] == booking_id
    assert result["user_id"] == user_id
    assert result["resource_id"] == resource_id
    assert result["start_time"] == "2026-12-01 10:00"
    assert result["end_time"] == "2026-12-01 11:00"
    assert result["status_name"] == "Pending"


def test_get_nonexistent_booking(db):
    result = get_booking(db, 99999)

    assert result is None
