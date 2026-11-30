import sqlite3

import pytest

from database import SCHEMA_PATH

@pytest.fixture
def connection():
    """Create a temporary in-memory database for testing."""
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        conn.executescript(file.read())

    yield conn
    conn.close()


def test_tables_exist(connection):
    """Check that all required tables exist."""
    cursor = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )

    tables = {row[0] for row in cursor.fetchall()}

    expected = {
        "users",
        "departments",
        "resources",
        "bookings",
        "booking_statuses",
    }

    assert expected.issubset(tables)


def test_initial_booking_statuses(connection):
    """Check that default booking statuses are inserted."""
    cursor = connection.execute(
        "SELECT status_name FROM booking_statuses"
    )

    statuses = {row[0] for row in cursor.fetchall()}

    assert statuses == {
        "Pending",
        "Confirmed",
        "Cancelled",
    }


def test_foreign_key_constraint(connection):
    """Check that invalid user references are rejected."""
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            """
            INSERT INTO bookings (
                user_id,
                resource_id,
                status_id,
                start_time,
                end_time
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                999,
                999,
                2,
                "2026-12-01 10:00",
                "2026-12-01 11:00",
            ),
        )


def test_invalid_resource_capacity(connection):
    """Check that a resource cannot have zero capacity."""
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            """
            INSERT INTO resources (
                resource_name,
                resource_type,
                location,
                capacity
            )
            VALUES (?, ?, ?, ?)
            """,
            ("Study Room A", "Study Room", "Library", 0),
        )
