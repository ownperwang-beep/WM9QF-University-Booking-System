
import sqlite3
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Database file location
DATABASE_PATH = BASE_DIR / "university_booking.db"

# SQL schema file
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection():
    """Create a database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Initialize the database using schema.sql."""
    with get_connection() as connection:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            sql_script = file.read()

        connection.executescript(sql_script)

    print("Database initialized successfully!")


def create_user(
    connection,
    full_name,
    email,
    role,
    department_id=None
):
    """
    Create a new user in the database.
    Return the ID of the newly created user.
    """

    if not full_name.strip():
        raise ValueError("Full name cannot be empty.")

    if not email.strip():
        raise ValueError("Email cannot be empty.")

    with connection:
        cursor = connection.execute(
            """
            INSERT INTO users (
                full_name,
                email,
                role,
                department_id
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                email.strip(),
                role,
                department_id
            )
        )

    return cursor.lastrowid


def create_resource(
    connection,
    resource_name,
    resource_type,
    location,
    capacity,
    is_available=1
):
    """
    Create a new learning resource.

    Returns the ID of the new resource.
    """

    if not resource_name.strip():
        raise ValueError("Resource name cannot be empty.")

    if not resource_type.strip():
        raise ValueError("Resource type cannot be empty.")

    if not location.strip():
        raise ValueError("Location cannot be empty.")

    with connection:
        cursor = connection.execute(
            """
            INSERT INTO resources (
                resource_name,
                resource_type,
                location,
                capacity,
                is_available
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                resource_name.strip(),
                resource_type.strip(),
                location.strip(),
                capacity,
                is_available
            )
        )

    return cursor.lastrowid

if __name__ == "__main__":
    initialize_database()

    with get_connection() as connection:
        cursor = connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        )

        tables = cursor.fetchall()

        print("\nCreated tables:")
        for table in tables:
            print("-", table[0])


def update_user(connection, user_id, full_name, email, role):
    """Update an existing user's details."""

    full_name = full_name.strip()
    email = email.strip()

    if not full_name or not email:
        raise ValueError("Full name and email cannot be empty.")

    if role not in ("Student", "Staff"):
        raise ValueError("Invalid user role.")

    with connection:
        cursor = connection.execute(
            """
            UPDATE users
            SET full_name = ?, email = ?, role = ?
            WHERE user_id = ?
            """,
            (full_name, email, role, user_id)
        )

    return cursor.rowcount > 0


def update_resource(
    connection,
    resource_id,
    resource_name,
    resource_type,
    location,
    capacity,
    is_available
):
    """Update an existing learning resource."""

    resource_name = resource_name.strip()
    location = location.strip()

    if not resource_name or not location:
        raise ValueError(
            "Resource name and location cannot be empty."
        )

    if capacity <= 0:
        raise ValueError("Capacity must be greater than zero.")

    if is_available not in (0, 1, False, True):
        raise ValueError("Invalid availability value.")

    with connection:
        cursor = connection.execute(
            """
            UPDATE resources
            SET resource_name = ?,
                resource_type = ?,
                location = ?,
                capacity = ?,
                is_available = ?
            WHERE resource_id = ?
            """,
            (
                resource_name,
                resource_type,
                location,
                capacity,
                int(is_available),
                resource_id
            )
        )

    return cursor.rowcount > 0
