
import sqlite3

import pytest

from database import SCHEMA_PATH, create_resource


@pytest.fixture
def db():
    """Create a fresh database for each test."""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")

    sql_script = SCHEMA_PATH.read_text(
        encoding="utf-8"
    )
    connection.executescript(sql_script)

    yield connection
    connection.close()


def test_create_resource(db):
    """A valid resource can be created."""
    resource_id = create_resource(
        db,
        "Study Room A",
        "Study Room",
        "Library Floor 2",
        6
    )

    result = db.execute(
        """
        SELECT resource_name, resource_type,
               location, capacity, is_available
        FROM resources
        WHERE resource_id = ?
        """,
        (resource_id,)
    ).fetchone()

    assert result == (
        "Study Room A",
        "Study Room",
        "Library Floor 2",
        6,
        1
    )


def test_invalid_capacity(db):
    """Resource capacity must be positive."""
    with pytest.raises(sqlite3.IntegrityError):
        create_resource(
            db,
            "Invalid Room",
            "Study Room",
            "Library",
            0
        )


def test_unavailable_resource(db):
    """A resource can be marked as unavailable."""
    resource_id = create_resource(
        db,
        "Computer Lab B",
        "Computer Lab",
        "Engineering Building",
        30,
        is_available=0
    )

    result = db.execute(
        """
        SELECT is_available
        FROM resources
        WHERE resource_id = ?
        """,
        (resource_id,)
    ).fetchone()

    assert result[0] == 0
