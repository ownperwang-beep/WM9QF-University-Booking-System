
import sqlite3

import pytest

from database import SCHEMA_PATH, create_user


@pytest.fixture
def db():
    """Create an isolated database for each test."""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")

    sql_script = SCHEMA_PATH.read_text(encoding="utf-8")
    connection.executescript(sql_script)

    yield connection
    connection.close()


def test_create_user(db):
    """A valid user should be created successfully."""
    user_id = create_user(
        db,
        "Alice Smith",
        "alice@warwick.ac.uk",
        "Student"
    )

    result = db.execute(
        "SELECT full_name, email, role "
        "FROM users WHERE user_id = ?",
        (user_id,)
    ).fetchone()

    assert result == (
        "Alice Smith",
        "alice@warwick.ac.uk",
        "Student"
    )


def test_duplicate_email(db):
    """Duplicate email addresses should be rejected."""
    create_user(
        db, "Alice Smith",
        "alice@warwick.ac.uk", "Student"
    )

    with pytest.raises(sqlite3.IntegrityError):
        create_user(
            db, "Alice Jones",
            "alice@warwick.ac.uk", "Student"
        )


def test_invalid_role(db):
    """Only valid user roles should be accepted."""
    with pytest.raises(sqlite3.IntegrityError):
        create_user(
            db, "Bob Smith",
            "bob@warwick.ac.uk",
            "Unknown"
        )
