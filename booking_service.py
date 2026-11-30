
from datetime import datetime
import sqlite3


class BookingConflictError(Exception):
    """Raised when a resource has an overlapping booking."""
    pass


def create_booking(
    connection,
    user_id,
    resource_id,
    start_time,
    end_time
):
    """
    Create a booking after checking:
    1. Valid start and end times.
    2. Resource availability.
    3. Overlapping active bookings.
    """

    # Step 1: Validate the date and time format.
    try:
        start = datetime.strptime(
            start_time, "%Y-%m-%d %H:%M"
        )
        end = datetime.strptime(
            end_time, "%Y-%m-%d %H:%M"
        )
    except (ValueError, TypeError):
        raise ValueError(
            "Invalid datetime format. Use YYYY-MM-DD HH:MM."
        )

    if start >= end:
        raise ValueError(
            "End time must be later than start time."
        )

    # Step 2: Check resource availability.
    resource = connection.execute(
        """
        SELECT is_available
        FROM resources
        WHERE resource_id = ?
        """,
        (resource_id,)
    ).fetchone()

    if resource is None:
        raise ValueError("Resource does not exist.")

    if resource[0] != 1:
        raise ValueError(
            "This resource is currently unavailable."
        )

    # Step 3: Check for overlapping bookings.
    # Two time intervals overlap when:
    # existing_start < new_end
    # AND existing_end > new_start.
    #
    # Cancelled bookings do not block availability.
    conflict = connection.execute(
        """
        SELECT b.booking_id
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE b.resource_id = ?
          AND s.status_name != 'Cancelled'
          AND b.start_time < ?
          AND b.end_time > ?
        LIMIT 1
        """,
        (resource_id, end_time, start_time)
    ).fetchone()

    if conflict is not None:
        raise BookingConflictError(
            "This resource is already booked "
            "during the selected time."
        )

    # Step 4: Get the Pending status ID.
    status = connection.execute(
        """
        SELECT status_id
        FROM booking_statuses
        WHERE status_name = 'Pending'
        """
    ).fetchone()

    if status is None:
        raise ValueError(
            "Pending booking status is missing."
        )

    # Step 5: Insert the new booking.
    with connection:
        cursor = connection.execute(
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
                user_id,
                resource_id,
                status[0],
                start_time,
                end_time
            )
        )

    return cursor.lastrowid

def get_booking(connection, booking_id):
    """
    Retrieve a booking by its ID.

    Return a dictionary containing booking details.
    Return None if the booking does not exist.
    """

    cursor = connection.execute(
        """
        SELECT
            b.booking_id,
            b.user_id,
            b.resource_id,
            b.start_time,
            b.end_time,
            s.status_name
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE b.booking_id = ?
        """,
        (booking_id,)
    )

    row = cursor.fetchone()

    if row is None:
        return None

    return {
        "booking_id": row[0],
        "user_id": row[1],
        "resource_id": row[2],
        "start_time": row[3],
        "end_time": row[4],
        "status_name": row[5]
    }


def update_booking(
    connection,
    booking_id,
    start_time,
    end_time
):
    """
    Update the start and end times of an existing booking.

    Return True if updated.
    Return False if the booking does not exist.
    """

    # Step 1: Check whether the booking exists.
    booking = get_booking(connection, booking_id)

    if booking is None:
        return False

    # Step 2: Validate the new date and time.
    try:
        start = datetime.strptime(
            start_time, "%Y-%m-%d %H:%M"
        )
        end = datetime.strptime(
            end_time, "%Y-%m-%d %H:%M"
        )
    except (ValueError, TypeError):
        raise ValueError(
            "Invalid datetime format. Use YYYY-MM-DD HH:MM."
        )

    if start >= end:
        raise ValueError(
            "End time must be later than start time."
        )

    # Step 3: Check for overlapping bookings.
    # Exclude this booking from the conflict check.
    conflict = connection.execute(
        """
        SELECT b.booking_id
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE b.resource_id = ?
          AND b.booking_id != ?
          AND s.status_name != 'Cancelled'
          AND b.start_time < ?
          AND b.end_time > ?
        LIMIT 1
        """,
        (
            booking["resource_id"],
            booking_id,
            end_time,
            start_time
        )
    ).fetchone()

    if conflict is not None:
        raise BookingConflictError(
            "This resource is already booked "
            "during the selected time."
        )

    # Step 4: Update the booking.
    with connection:
        connection.execute(
            """
            UPDATE bookings
            SET start_time = ?,
                end_time = ?
            WHERE booking_id = ?
            """,
            (start_time, end_time, booking_id)
        )

    return True


def delete_booking(connection, booking_id):
    """
    Delete a booking by its ID.

    Return True if the booking was deleted.
    Return False if the booking does not exist.
    """

    with connection:
        cursor = connection.execute(
            """
            DELETE FROM bookings
            WHERE booking_id = ?
            """,
            (booking_id,)
        )

    return cursor.rowcount > 0


def search_bookings(
    connection,
    user_id=None,
    resource_id=None,
    status=None,
    date=None
):
    """
    Search bookings using optional filters.

    All filters are optional and can be combined.
    Return a list of dictionaries.
    """

    query = """
        SELECT
            b.booking_id,
            b.user_id,
            b.resource_id,
            b.start_time,
            b.end_time,
            s.status_name,
            u.full_name,
            r.resource_name
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        JOIN users AS u
            ON b.user_id = u.user_id
        JOIN resources AS r
            ON b.resource_id = r.resource_id
        WHERE 1 = 1
    """

    params = []

    if user_id is not None:
        query += " AND b.user_id = ?"
        params.append(user_id)

    if resource_id is not None:
        query += " AND b.resource_id = ?"
        params.append(resource_id)

    if status is not None:
        query += " AND s.status_name = ?"
        params.append(status)

    if date is not None:
        query += " AND substr(b.start_time, 1, 10) = ?"
        params.append(date)

    query += " ORDER BY b.start_time ASC, b.booking_id ASC"

    cursor = connection.execute(query, params)
    rows = cursor.fetchall()

    results = []

    for row in rows:
        results.append({
            "booking_id": row[0],
            "user_id": row[1],
            "resource_id": row[2],
            "start_time": row[3],
            "end_time": row[4],
            "status_name": row[5],
            "full_name": row[6],
            "resource_name": row[7]
        })

    return results


def cancel_booking(connection, booking_id):
    """
    Cancel an existing booking without deleting it.

    Return True if cancellation succeeds.
    Return False if the booking does not exist
    or has already been cancelled.
    """

    with connection:
        cursor = connection.execute(
            """
            UPDATE bookings
            SET status_id = (
                SELECT status_id
                FROM booking_statuses
                WHERE status_name = 'Cancelled'
            )
            WHERE booking_id = ?
              AND status_id != (
                  SELECT status_id
                  FROM booking_statuses
                  WHERE status_name = 'Cancelled'
              )
            """,
            (booking_id,)
        )

    return cursor.rowcount > 0

