
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import (
    create_booking,
    get_booking,
    cancel_booking
)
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
def sample_booking(db):
    user_id = create_user(
        db, "Alice Smith",
        "alice@warwick.ac.uk", "Student"
    )

    resource_id = create_resource(
        db, "Study Room A",
        "Study Room", "Library", 6
    )

    booking_id = create_booking(
        db, user_id, resource_id,
        "2026-12-10 10:00",
        "2026-12-10 11:00"
    )

    return booking_id, user_id, resource_id


def test_cancel_booking(db, sample_booking):
    booking_id, _, _ = sample_booking

    assert cancel_booking(db, booking_id) is True

    booking = get_booking(db, booking_id)

    assert booking is not None
    assert booking["status_name"] == "Cancelled"


def test_cancel_nonexistent_booking(db):
    assert cancel_booking(db, 99999) is False


def test_cancel_already_cancelled(db, sample_booking):
    booking_id, _, _ = sample_booking

    assert cancel_booking(db, booking_id) is True
    assert cancel_booking(db, booking_id) is False


def test_cancelled_booking_frees_slot(db, sample_booking):
    booking_id, user_id, resource_id = sample_booking

    cancel_booking(db, booking_id)

    new_id = create_booking(
        db, user_id, resource_id,
        "2026-12-10 10:00",
        "2026-12-10 11:00"
    )

    assert new_id != booking_id


def test_cancellation_updates_analytics(db, sample_booking):
    booking_id, _, _ = sample_booking

    cancel_booking(db, booking_id)

    result = get_cancellation_summary(db)

    assert result["total_bookings"] == 1
    assert result["cancelled_bookings"] == 1
    assert result["cancellation_rate"] == 100.0
