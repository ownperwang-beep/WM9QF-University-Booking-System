
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import (
    create_booking,
    get_booking,
    delete_booking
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
def sample_booking(db):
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


def test_delete_booking(db, sample_booking):
    booking_id, _, _ = sample_booking

    result = delete_booking(db, booking_id)

    assert result is True
    assert get_booking(db, booking_id) is None


def test_delete_nonexistent_booking(db):
    result = delete_booking(db, 99999)

    assert result is False


def test_deleted_booking_frees_time_slot(db, sample_booking):
    booking_id, user_id, resource_id = sample_booking

    delete_booking(db, booking_id)

    new_booking_id = create_booking(
        db,
        user_id,
        resource_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    assert new_booking_id is not None
    assert get_booking(db, new_booking_id) is not None
