
import sqlite3
import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking, search_bookings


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
    user1 = create_user(
        db, "Alice Smith", "alice@warwick.ac.uk", "Student"
    )
    user2 = create_user(
        db, "Bob Jones", "bob@warwick.ac.uk", "Student"
    )

    room = create_resource(
        db, "Study Room A", "Study Room", "Library", 6
    )
    lab = create_resource(
        db, "Computer Lab B", "Computer Lab", "Engineering", 30
    )

    booking1 = create_booking(
        db, user1, room,
        "2026-12-01 10:00", "2026-12-01 11:00"
    )
    booking2 = create_booking(
        db, user2, lab,
        "2026-12-02 14:00", "2026-12-02 15:00"
    )
    booking3 = create_booking(
        db, user1, room,
        "2026-12-03 09:00", "2026-12-03 10:00"
    )

    return {
        "user1": user1,
        "user2": user2,
        "room": room,
        "lab": lab,
        "booking1": booking1,
        "booking2": booking2,
        "booking3": booking3
    }


def test_search_all(db, sample_bookings):
    results = search_bookings(db)
    assert len(results) == 3


def test_search_by_user(db, sample_bookings):
    results = search_bookings(
        db, user_id=sample_bookings["user1"]
    )
    assert len(results) == 2
    assert all(
        item["user_id"] == sample_bookings["user1"]
        for item in results
    )


def test_search_by_resource(db, sample_bookings):
    results = search_bookings(
        db, resource_id=sample_bookings["lab"]
    )
    assert len(results) == 1
    assert results[0]["resource_id"] == sample_bookings["lab"]


def test_search_by_status(db, sample_bookings):
    results = search_bookings(db, status="Pending")
    assert len(results) == 3


def test_search_by_date(db, sample_bookings):
    results = search_bookings(db, date="2026-12-02")
    assert len(results) == 1
    assert results[0]["booking_id"] == sample_bookings["booking2"]


def test_search_no_results(db, sample_bookings):
    results = search_bookings(db, date="2026-12-31")
    assert results == []
