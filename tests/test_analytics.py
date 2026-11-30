
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user, create_resource
from booking_service import create_booking
from analytics import get_resource_popularity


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
        db, "Study Room A", "Study Room", "Library", 6
    )

    lab_id = create_resource(
        db, "Computer Lab B", "Computer Lab",
        "Engineering", 30
    )

    create_booking(
        db, user_id, room_id,
        "2026-12-01 10:00",
        "2026-12-01 11:00"
    )

    create_booking(
        db, user_id, room_id,
        "2026-12-02 10:00",
        "2026-12-02 11:00"
    )

    create_booking(
        db, user_id, lab_id,
        "2026-12-03 14:00",
        "2026-12-03 15:00"
    )

    return room_id, lab_id


def test_resource_popularity(db, sample_bookings):
    results = get_resource_popularity(db)

    assert len(results) == 2
    assert results[0]["resource_name"] == "Study Room A"
    assert results[0]["booking_count"] == 2
    assert results[1]["resource_name"] == "Computer Lab B"
    assert results[1]["booking_count"] == 1


def test_popularity_excludes_cancelled(db, sample_bookings):
    room_id, _ = sample_bookings

    db.execute(
        """
        UPDATE bookings
        SET status_id = (
            SELECT status_id
            FROM booking_statuses
            WHERE status_name = 'Cancelled'
        )
        WHERE resource_id = ?
        AND start_time = '2026-12-01 10:00'
        """,
        (room_id,)
    )
    db.commit()

    results = get_resource_popularity(db)

    assert results[0]["resource_name"] == "Computer Lab B" or (
        results[0]["booking_count"] == 1
    )

    assert all(
        item["booking_count"] == 1
        for item in results
    )


def test_popularity_empty_database(db):
    results = get_resource_popularity(db)

    assert results == []
