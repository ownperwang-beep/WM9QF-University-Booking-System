
import matplotlib.pyplot as plt


def create_resource_popularity_chart(data):
    """
    Create a bar chart showing the most popular
    university learning resources.

    Return a Matplotlib Figure object.
    """

    fig, ax = plt.subplots(figsize=(9, 5))

    if not data:
        ax.text(
            0.5,
            0.5,
            "No booking data available",
            ha="center",
            va="center",
            transform=ax.transAxes
        )
    else:
        resource_names = [
            item["resource_name"]
            for item in data
        ]

        booking_counts = [
            item["booking_count"]
            for item in data
        ]

        bars = ax.bar(
            resource_names,
            booking_counts
        )

        ax.bar_label(bars, padding=3)

        ax.set_xlabel("Learning Resource")
        ax.set_ylabel("Number of Bookings")

        ax.tick_params(
            axis="x",
            rotation=25
        )

    ax.set_title("Most Popular Learning Resources")
    fig.tight_layout()

    return fig


def create_busiest_hours_chart(data):
    """Create a bar chart of the busiest booking hours."""

    fig, ax = plt.subplots(figsize=(9, 5))

    if not data:
        ax.text(
            0.5, 0.5, "No booking data available",
            ha="center", va="center",
            transform=ax.transAxes
        )
    else:
        # Display hours in chronological order.
        sorted_data = sorted(
            data,
            key=lambda item: item["hour"]
        )

        hours = [
            item["hour"] for item in sorted_data
        ]
        counts = [
            item["booking_count"] for item in sorted_data
        ]

        bars = ax.bar(hours, counts)
        ax.bar_label(bars, padding=3)

        ax.set_xlabel("Hour of Day")
        ax.set_ylabel("Number of Bookings")

    ax.set_title("Busiest Booking Hours")
    fig.tight_layout()

    return fig


def create_booking_trends_chart(data):
    """Create a monthly booking trends line chart."""

    fig, ax = plt.subplots(figsize=(9, 5))

    if not data:
        ax.text(
            0.5, 0.5, "No booking data available",
            ha="center", va="center",
            transform=ax.transAxes
        )
    else:
        months = [
            item["month"] for item in data
        ]
        counts = [
            item["booking_count"] for item in data
        ]

        ax.plot(
            months,
            counts,
            marker="o",
            linewidth=2
        )

        ax.set_xlabel("Month")
        ax.set_ylabel("Number of Bookings")

        ax.tick_params(
            axis="x",
            rotation=25
        )

    ax.set_title("Monthly Booking Trends")
    fig.tight_layout()

    return fig


def create_cancellation_chart(data):
    """Create a pie chart of booking cancellation status."""

    fig, ax = plt.subplots(figsize=(7, 5))

    total = data["total_bookings"]
    cancelled = data["cancelled_bookings"]
    active = total - cancelled

    if total == 0:
        ax.text(
            0.5, 0.5, "No booking data available",
            ha="center", va="center",
            transform=ax.transAxes
        )
    else:
        ax.pie(
            [active, cancelled],
            labels=["Not Cancelled", "Cancelled"],
            autopct="%1.1f%%",
            startangle=90
        )
        ax.axis("equal")

    ax.set_title("Booking Cancellation Summary")
    fig.tight_layout()

    return fig
