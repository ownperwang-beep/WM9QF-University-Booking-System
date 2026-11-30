
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from visualisation import create_resource_popularity_chart


def test_resource_popularity_chart():
    data = [
        {"resource_name": "Study Room A", "booking_count": 5},
        {"resource_name": "Computer Lab B", "booking_count": 3}
    ]

    fig = create_resource_popularity_chart(data)

    assert isinstance(fig, plt.Figure)

    ax = fig.axes[0]

    assert len(ax.patches) == 2
    assert ax.get_title() == "Most Popular Learning Resources"

    plt.close(fig)


def test_resource_popularity_chart_empty():
    fig = create_resource_popularity_chart([])

    assert isinstance(fig, plt.Figure)
    assert len(fig.axes[0].patches) == 0

    plt.close(fig)


from visualisation import (
    create_busiest_hours_chart,
    create_booking_trends_chart,
    create_cancellation_chart
)


def test_busiest_hours_chart():
    data = [
        {"hour": "10:00", "booking_count": 5},
        {"hour": "11:00", "booking_count": 3}
    ]

    fig = create_busiest_hours_chart(data)

    assert isinstance(fig, plt.Figure)
    assert len(fig.axes[0].patches) == 2
    assert fig.axes[0].get_title() == "Busiest Booking Hours"

    plt.close(fig)


def test_busiest_hours_chart_empty():
    fig = create_busiest_hours_chart([])

    assert isinstance(fig, plt.Figure)
    assert len(fig.axes[0].patches) == 0

    plt.close(fig)


def test_booking_trends_chart():
    data = [
        {"month": "2026-10", "booking_count": 2},
        {"month": "2026-11", "booking_count": 4}
    ]

    fig = create_booking_trends_chart(data)

    assert isinstance(fig, plt.Figure)
    assert len(fig.axes[0].lines) == 1
    assert fig.axes[0].get_title() == "Monthly Booking Trends"

    plt.close(fig)


def test_booking_trends_chart_empty():
    fig = create_booking_trends_chart([])

    assert isinstance(fig, plt.Figure)
    assert len(fig.axes[0].lines) == 0

    plt.close(fig)


def test_cancellation_chart():
    data = {
        "total_bookings": 10,
        "cancelled_bookings": 2,
        "cancellation_rate": 20.0
    }

    fig = create_cancellation_chart(data)

    assert isinstance(fig, plt.Figure)
    assert fig.axes[0].get_title() == "Booking Cancellation Summary"

    plt.close(fig)


def test_cancellation_chart_empty():
    data = {
        "total_bookings": 0,
        "cancelled_bookings": 0,
        "cancellation_rate": 0.0
    }

    fig = create_cancellation_chart(data)

    assert isinstance(fig, plt.Figure)

    plt.close(fig)
