
def get_resource_popularity(connection):
    """
    Count active bookings for each resource.

    Cancelled bookings are excluded.
    Results are ordered by booking count (descending).
    """

    cursor = connection.execute(
        """
        SELECT
            r.resource_id,
            r.resource_name,
            COUNT(b.booking_id) AS booking_count
        FROM resources AS r
        JOIN bookings AS b
            ON r.resource_id = b.resource_id
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE s.status_name != 'Cancelled'
        GROUP BY r.resource_id, r.resource_name
        ORDER BY
            booking_count DESC,
            r.resource_name ASC
        """
    )

    rows = cursor.fetchall()

    return [
        {
            "resource_id": row[0],
            "resource_name": row[1],
            "booking_count": row[2]
        }
        for row in rows
    ]


def get_busiest_days(connection):
    """
    Count active bookings for each date.

    Cancelled bookings are excluded.
    Results are ordered by booking count (descending),
    then by booking date (ascending).
    """

    cursor = connection.execute(
        """
        SELECT
            substr(b.start_time, 1, 10) AS booking_date,
            COUNT(b.booking_id) AS booking_count
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE s.status_name != 'Cancelled'
        GROUP BY substr(b.start_time, 1, 10)
        ORDER BY
            booking_count DESC,
            booking_date ASC
        """
    )

    rows = cursor.fetchall()

    return [
        {
            "booking_date": row[0],
            "booking_count": row[1]
        }
        for row in rows
    ]


def get_busiest_hours(connection):
    """
    Count how many active bookings overlap each hour.

    Cancelled bookings are excluded.
    Each booking contributes once to every hour it overlaps.
    Results are sorted by booking count (descending).
    """

    from datetime import datetime, timedelta
    from collections import defaultdict

    cursor = connection.execute(
        """
        SELECT
            b.start_time,
            b.end_time
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE s.status_name != 'Cancelled'
        """
    )

    rows = cursor.fetchall()
    hourly_counts = defaultdict(int)

    for start_time, end_time in rows:
        start = datetime.strptime(
            start_time, "%Y-%m-%d %H:%M"
        )
        end = datetime.strptime(
            end_time, "%Y-%m-%d %H:%M"
        )

        # Start from the beginning of the first hour.
        current = start.replace(minute=0, second=0)

        # Count each hour that overlaps the booking.
        while current < end:
            next_hour = current + timedelta(hours=1)

            if next_hour > start:
                hour_label = current.strftime("%H:00")
                hourly_counts[hour_label] += 1

            current = next_hour

    results = [
        {
            "hour": hour,
            "booking_count": count
        }
        for hour, count in hourly_counts.items()
    ]

    results.sort(
        key=lambda item: (
            -item["booking_count"],
            item["hour"]
        )
    )

    return results


def get_cancellation_summary(connection):
    """
    Calculate the total number of bookings,
    cancelled bookings and cancellation rate.

    Hard-deleted bookings are not included.
    """

    cursor = connection.execute(
        """
        SELECT
            COUNT(b.booking_id) AS total_bookings,
            COALESCE(
                SUM(
                    CASE
                        WHEN s.status_name = 'Cancelled'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ) AS cancelled_bookings
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        """
    )

    row = cursor.fetchone()

    total_bookings = row[0]
    cancelled_bookings = row[1]

    if total_bookings == 0:
        cancellation_rate = 0.0
    else:
        cancellation_rate = round(
            cancelled_bookings / total_bookings * 100,
            2
        )

    return {
        "total_bookings": total_bookings,
        "cancelled_bookings": cancelled_bookings,
        "cancellation_rate": cancellation_rate
    }


def get_booking_trends(connection):
    """
    Count active bookings by month.

    Cancelled bookings are excluded.
    Results are sorted chronologically.
    """

    cursor = connection.execute(
        """
        SELECT
            substr(b.start_time, 1, 7) AS month,
            COUNT(b.booking_id) AS booking_count
        FROM bookings AS b
        JOIN booking_statuses AS s
            ON b.status_id = s.status_id
        WHERE s.status_name != 'Cancelled'
        GROUP BY substr(b.start_time, 1, 7)
        ORDER BY month ASC
        """
    )

    rows = cursor.fetchall()

    return [
        {
            "month": row[0],
            "booking_count": row[1]
        }
        for row in rows
    ]
