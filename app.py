
import sqlite3
from pathlib import Path
from datetime import date, time, datetime

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from database import create_resource, create_user

from analytics import (
    get_resource_popularity,
    get_busiest_days,
    get_busiest_hours,
    get_cancellation_summary,
    get_booking_trends
)

from visualisation import (
    create_resource_popularity_chart,
    create_busiest_hours_chart,
    create_booking_trends_chart,
    create_cancellation_chart
)

from booking_service import (
    search_bookings,
    create_booking,
    get_booking,
    update_booking,
    cancel_booking,
    delete_booking,
    BookingConflictError
)


# ==========================================
# 1. Application Configuration
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "university_booking.db"

st.set_page_config(
    page_title="University Resource Booking System",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. Database and Helper Functions
# ==========================================

def get_connection():
    """Create a SQLite database connection."""

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def display_chart(fig):
    """Display and close a Matplotlib figure."""

    st.pyplot(fig)
    plt.close(fig)


def get_users(connection):
    """Retrieve registered users."""

    return connection.execute(
        """
        SELECT user_id, full_name, role
        FROM users
        ORDER BY full_name
        """
    ).fetchall()


def get_resources(connection, available_only=False):
    """Retrieve learning resources."""

    query = """
        SELECT
            resource_id,
            resource_name,
            resource_type,
            location,
            capacity,
            is_available
        FROM resources
    """

    if available_only:
        query += " WHERE is_available = 1"

    query += " ORDER BY resource_name, resource_id"

    return connection.execute(query).fetchall()


def format_datetime(date_value, time_value):
    """Format date and time for SQLite."""

    return (
        f"{date_value.isoformat()} "
        f"{time_value.strftime('%H:%M')}"
    )


def get_all_bookings(connection):
    """Retrieve all booking records."""

    return search_bookings(connection)


def booking_label(booking):
    """Create a readable booking label."""

    return (
        f"#{booking['booking_id']} | "
        f"{booking['resource_name']} | "
        f"{booking['start_time']} | "
        f"{booking['status_name']}"
    )


def resource_label(resource):
    """Show resource ID to distinguish duplicate names."""

    return (
        f"#{resource[0]} - "
        f"{resource[1]} | "
        f"{resource[3]}"
    )


def show_booking_error(error):
    """Display a user-friendly booking error."""

    if isinstance(error, BookingConflictError):
        st.error(f"Booking Conflict: {error}")

    elif isinstance(error, ValueError):
        st.error(f"Invalid Booking: {error}")

    else:
        st.error(
            "The booking operation could not be completed."
        )


def show_flash_message():
    """Display messages after successful page refresh."""

    message = st.session_state.pop(
        "flash_success",
        None
    )

    if message:
        st.success(message)


# ==========================================
# 3. Dashboard Page
# ==========================================

def show_dashboard(connection):

    st.header("System Overview")

    summary = get_cancellation_summary(connection)

    resource_count = connection.execute(
        "SELECT COUNT(*) FROM resources"
    ).fetchone()[0]

    user_count = connection.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Resources",
        resource_count
    )

    col2.metric(
        "Registered Users",
        user_count
    )

    col3.metric(
        "Total Bookings",
        summary["total_bookings"]
    )

    col4.metric(
        "Cancellation Rate",
        f"{summary['cancellation_rate']:.1f}%"
    )

    st.divider()

    st.subheader("Recent Bookings")

    bookings = get_all_bookings(connection)

    if bookings:

        recent = sorted(
            bookings,
            key=lambda item: item["booking_id"],
            reverse=True
        )[:10]

        st.dataframe(
            pd.DataFrame(recent),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No booking records available."
        )



def show_users(connection):
    """Display, create and update registered users."""

    st.header("User Management")

    tab1, tab2, tab3 = st.tabs([
        "View Users",
        "Add User",
        "Update User"
    ])

    # =====================================
    # Tab 1: View Users
    # =====================================

    with tab1:
        st.subheader("Registered Users")

        users = pd.read_sql_query(
            """
            SELECT
                user_id AS "User ID",
                full_name AS "Full Name",
                email AS "Email",
                role AS "Role"
            FROM users
            ORDER BY user_id
            """,
            connection
        )

        if users.empty:
            st.info("No registered users found.")
        else:
            st.dataframe(
                users,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total registered users: {len(users)}"
            )

    # =====================================
    # Tab 2: Add User
    # =====================================

    with tab2:
        st.subheader("Register New User")

        with st.form("add_user_form"):
            full_name = st.text_input(
                "Full Name",
                placeholder="e.g. David Wilson"
            )

            email = st.text_input(
                "Email Address",
                placeholder="e.g. david@warwick.ac.uk"
            )

            role = st.selectbox(
                "User Role",
                ["Student", "Staff"]
            )

            submitted = st.form_submit_button(
                "Add User",
                type="primary",
                use_container_width=True
            )

        if submitted:
            if not full_name.strip() or not email.strip():
                st.error(
                    "Full name and email are required."
                )
            else:
                try:
                    user_id = create_user(
                        connection,
                        full_name.strip(),
                        email.strip(),
                        role
                    )

                    st.success(
                        f"User #{user_id} created successfully!"
                    )

                except sqlite3.IntegrityError:
                    st.error(
                        "The email address is already registered."
                    )

                except ValueError as error:
                    st.error(f"Invalid User: {error}")

                except sqlite3.Error:
                    st.error(
                        "Database error while creating user."
                    )

    # =====================================
    # Tab 3: Update User
    # =====================================

    with tab3:
        st.subheader("Update Registered User")

        user_rows = connection.execute(
            """
            SELECT user_id, full_name, email, role
            FROM users
            ORDER BY user_id
            """
        ).fetchall()

        if not user_rows:
            st.info("No registered users available.")

        else:
            user_map = {
                row[0]: row for row in user_rows
            }

            selected_id = st.selectbox(
                "Select User to Update",
                options=list(user_map),
                format_func=lambda user_id: (
                    f"#{user_id} - {user_map[user_id][1]}"
                ),
                key="update_user_id"
            )

            selected = user_map[selected_id]

            with st.form(
                f"update_user_form_{selected_id}"
            ):
                new_name = st.text_input(
                    "Full Name",
                    value=selected[1]
                )

                new_email = st.text_input(
                    "Email Address",
                    value=selected[2]
                )

                role_options = [
                    "Student",
                    "Staff"
                ]

                new_role = st.selectbox(
                    "User Role",
                    options=role_options,
                    index=role_options.index(selected[3])
                )

                update_submitted = st.form_submit_button(
                    "Update User",
                    type="primary",
                    use_container_width=True
                )

            if update_submitted:
                if not new_name.strip() or not new_email.strip():
                    st.error(
                        "Full name and email cannot be empty."
                    )

                else:
                    try:
                        with connection:
                            cursor = connection.execute(
                                """
                                UPDATE users
                                SET
                                    full_name = ?,
                                    email = ?,
                                    role = ?
                                WHERE user_id = ?
                                """,
                                (
                                    new_name.strip(),
                                    new_email.strip(),
                                    new_role,
                                    selected_id
                                )
                            )

                        if cursor.rowcount > 0:
                            st.success(
                                f"User #{selected_id} "
                                "updated successfully!"
                            )

                            st.info(
                                "Refresh the page or open "
                                "View Users to see the changes."
                            )
                        else:
                            st.warning("User not found.")

                    except sqlite3.IntegrityError:
                        st.error(
                            "The email address is already "
                            "registered by another user."
                        )

                    except sqlite3.Error:
                        st.error(
                            "Database error while updating user."
                        )



# ==========================================
# 4. Resources Page
# ==========================================

def show_resources(connection):

    st.header("Learning Resource Management")

    show_flash_message()

    tab1, tab2, tab3 = st.tabs([
        "View Resources",
        "Add Resource",
        "Update Resource"
    ])

    # --------------------------------------
    # 4.1 View Resources
    # --------------------------------------

    with tab1:

        st.subheader("Learning Resources")

        resources = get_resources(connection)

        if resources:

            records = []

            for resource in resources:

                records.append({
                    "Resource ID": resource[0],
                    "Resource Name": resource[1],
                    "Resource Type": resource[2],
                    "Location": resource[3],
                    "Capacity": resource[4],
                    "Availability": (
                        "Available"
                        if resource[5] == 1
                        else "Unavailable"
                    )
                })

            st.dataframe(
                pd.DataFrame(records),
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total resources: {len(records)}"
            )

        else:
            st.info(
                "No learning resources available."
            )

    # --------------------------------------
    # 4.2 Add Resource
    # --------------------------------------

    with tab2:

        st.subheader("Add New Learning Resource")

        with st.form("add_resource_form"):

            resource_name = st.text_input(
                "Resource Name",
                placeholder="e.g. Study Room D"
            )

            resource_type = st.selectbox(
                "Resource Type",
                [
                    "Study Room",
                    "Computer Lab",
                    "Specialist Equipment",
                    "Other"
                ]
            )

            location = st.text_input(
                "Location",
                placeholder="e.g. Library Floor 4"
            )

            capacity = st.number_input(
                "Capacity",
                min_value=1,
                value=6,
                step=1
            )

            is_available = st.checkbox(
                "Available for Booking",
                value=True
            )

            submitted = st.form_submit_button(
                "Add Resource",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not resource_name.strip():
                st.error(
                    "Resource name cannot be empty."
                )

            elif not location.strip():
                st.error(
                    "Location cannot be empty."
                )

            else:

                try:

                    resource_id = create_resource(
                        connection,
                        resource_name.strip(),
                        resource_type,
                        location.strip(),
                        int(capacity),
                        int(is_available)
                    )

                    st.success(
                        f"Resource #{resource_id} "
                        "created successfully!"
                    )

                    st.info(
                        "Open View Resources to see "
                        "the newly created resource."
                    )

                except ValueError as error:

                    st.error(
                        f"Invalid Resource: {error}"
                    )

                except sqlite3.Error as error:

                    st.error(
                        f"Unable to create resource: {error}"
                    )

    # --------------------------------------
    # 4.3 Update Resource
    # --------------------------------------

    with tab3:

        st.subheader("Update Learning Resource")

        resources = get_resources(connection)

        if not resources:

            st.info(
                "No resources available to update."
            )

        else:

            resource_map = {
                resource[0]: resource
                for resource in resources
            }

            # Show IDs to distinguish duplicate names.
            selected_id = st.selectbox(
                "Select Resource to Update",
                options=list(resource_map),
                format_func=lambda resource_id: (
                    resource_label(
                        resource_map[resource_id]
                    )
                ),
                key="update_resource_id"
            )

            selected = resource_map[selected_id]

            st.caption(
                f"Editing Resource ID: {selected_id}"
            )

            type_options = [
                "Study Room",
                "Computer Lab",
                "Specialist Equipment",
                "Other"
            ]

            if selected[2] not in type_options:
                type_options.append(selected[2])

            # A unique form key resets values when
            # a different resource is selected.
            with st.form(
                f"update_resource_form_{selected_id}"
            ):

                new_name = st.text_input(
                    "Resource Name",
                    value=selected[1]
                )

                new_type = st.selectbox(
                    "Resource Type",
                    options=type_options,
                    index=type_options.index(
                        selected[2]
                    )
                )

                new_location = st.text_input(
                    "Location",
                    value=selected[3]
                )

                new_capacity = st.number_input(
                    "Capacity",
                    min_value=1,
                    value=int(selected[4]),
                    step=1
                )

                new_availability = st.checkbox(
                    "Available for Booking",
                    value=bool(selected[5])
                )

                update_submitted = st.form_submit_button(
                    "Update Resource",
                    type="primary",
                    use_container_width=True
                )

            if update_submitted:

                if not new_name.strip():
                    st.error(
                        "Resource name cannot be empty."
                    )

                elif not new_location.strip():
                    st.error(
                        "Location cannot be empty."
                    )

                else:

                    try:

                        with connection:

                            cursor = connection.execute(
                                """
                                UPDATE resources
                                SET
                                    resource_name = ?,
                                    resource_type = ?,
                                    location = ?,
                                    capacity = ?,
                                    is_available = ?
                                WHERE resource_id = ?
                                """,
                                (
                                    new_name.strip(),
                                    new_type,
                                    new_location.strip(),
                                    int(new_capacity),
                                    int(new_availability),
                                    selected_id
                                )
                            )

                        if cursor.rowcount > 0:

                            st.session_state[
                                "flash_success"
                            ] = (
                                f"Resource #{selected_id} "
                                "updated successfully!"
                            )

                            st.rerun()

                        else:
                            st.warning(
                                "Resource not found."
                            )

                    except sqlite3.Error as error:

                        st.error(
                            f"Unable to update resource: {error}"
                        )


# ==========================================
# 5. View and Search Bookings
# ==========================================

def show_booking_search(connection):

    st.subheader("Search and View Bookings")

    users = get_users(connection)
    resources = get_resources(connection)

    user_options = {
        item[0]: item[1]
        for item in users
    }

    resource_options = {
        item[0]: item[1]
        for item in resources
    }

    col1, col2 = st.columns(2)

    with col1:

        selected_user = st.selectbox(
            "Filter by User",
            options=[None] + list(user_options),
            format_func=lambda value: (
                "All Users"
                if value is None
                else user_options[value]
            ),
            key="search_user"
        )

        selected_status = st.selectbox(
            "Filter by Status",
            options=[
                None,
                "Pending",
                "Confirmed",
                "Cancelled"
            ],
            format_func=lambda value: (
                "All Statuses"
                if value is None
                else value
            ),
            key="search_status"
        )

    with col2:

        selected_resource = st.selectbox(
            "Filter by Resource",
            options=[None] + list(resource_options),
            format_func=lambda value: (
                "All Resources"
                if value is None
                else (
                    f"#{value} - "
                    f"{resource_options[value]}"
                )
            ),
            key="search_resource"
        )

        use_date = st.checkbox(
            "Filter by Date",
            key="search_use_date"
        )

        selected_date = None

        if use_date:

            selected_date = st.date_input(
                "Booking Date",
                value=date.today(),
                key="search_date"
            )

    results = search_bookings(
        connection,
        user_id=selected_user,
        resource_id=selected_resource,
        status=selected_status,
        date=(
            selected_date.isoformat()
            if selected_date is not None
            else None
        )
    )

    st.divider()

    if results:

        st.dataframe(
            pd.DataFrame(results),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Matching bookings: {len(results)}"
        )

    else:
        st.info(
            "No bookings match the selected filters."
        )


# ==========================================
# 6. Create Booking
# ==========================================

def show_booking_create(connection):

    st.subheader("Create New Booking")

    users = get_users(connection)

    resources = get_resources(
        connection,
        available_only=True
    )

    if not users:
        st.warning(
            "No registered users available."
        )
        return

    if not resources:
        st.warning(
            "No available learning resources."
        )
        return

    user_options = {
        item[0]: f"{item[1]} ({item[2]})"
        for item in users
    }

    resource_options = {
        item[0]: (
            f"#{item[0]} - {item[1]} - {item[3]} "
            f"(Capacity: {item[4]})"
        )
        for item in resources
    }

    with st.form("create_booking_form"):

        user_id = st.selectbox(
            "Student / Staff",
            options=list(user_options),
            format_func=lambda value: (
                user_options[value]
            )
        )

        resource_id = st.selectbox(
            "Learning Resource",
            options=list(resource_options),
            format_func=lambda value: (
                resource_options[value]
            )
        )

        st.markdown("#### Booking Schedule")

        col1, col2 = st.columns(2)

        with col1:

            start_date = st.date_input(
                "Start Date",
                value=date.today()
            )

            start_time = st.time_input(
                "Start Time",
                value=time(10, 0),
                step=1800
            )

        with col2:

            end_date = st.date_input(
                "End Date",
                value=date.today()
            )

            end_time = st.time_input(
                "End Time",
                value=time(11, 0),
                step=1800
            )

        submitted = st.form_submit_button(
            "Create Booking",
            type="primary",
            use_container_width=True
        )

    if submitted:

        try:

            booking_id = create_booking(
                connection,
                user_id,
                resource_id,
                format_datetime(
                    start_date,
                    start_time
                ),
                format_datetime(
                    end_date,
                    end_time
                )
            )

            st.success(
                f"Booking #{booking_id} "
                "created successfully!"
            )

            st.info(
                "The booking has been saved "
                "with Pending status."
            )

        except (BookingConflictError, ValueError) as error:

            show_booking_error(error)

        except sqlite3.Error:

            st.error(
                "Database error while creating booking."
            )


# ==========================================
# 7. Update Booking
# ==========================================

def show_booking_update(connection):

    st.subheader("Update Booking")

    bookings = [
        item
        for item in get_all_bookings(connection)
        if item["status_name"] != "Cancelled"
    ]

    if not bookings:
        st.info(
            "No active bookings available to update."
        )
        return

    booking_map = {
        item["booking_id"]: item
        for item in bookings
    }

    selected_id = st.selectbox(
        "Select Booking to Update",
        options=list(booking_map),
        format_func=lambda value: (
            booking_label(booking_map[value])
        ),
        key="update_booking_id"
    )

    selected = get_booking(
        connection,
        selected_id
    )

    if selected is None:

        st.error(
            "Selected booking no longer exists."
        )
        return

    current_start = datetime.strptime(
        selected["start_time"],
        "%Y-%m-%d %H:%M"
    )

    current_end = datetime.strptime(
        selected["end_time"],
        "%Y-%m-%d %H:%M"
    )

    st.caption(
        "Update the booking time. "
        "Resource and owner remain unchanged."
    )

    with st.form(
        f"update_booking_form_{selected_id}"
    ):

        col1, col2 = st.columns(2)

        with col1:

            new_start_date = st.date_input(
                "New Start Date",
                value=current_start.date()
            )

            new_start_time = st.time_input(
                "New Start Time",
                value=current_start.time()
            )

        with col2:

            new_end_date = st.date_input(
                "New End Date",
                value=current_end.date()
            )

            new_end_time = st.time_input(
                "New End Time",
                value=current_end.time()
            )

        submitted = st.form_submit_button(
            "Update Booking",
            type="primary",
            use_container_width=True
        )

    if submitted:

        try:

            success = update_booking(
                connection,
                selected_id,
                format_datetime(
                    new_start_date,
                    new_start_time
                ),
                format_datetime(
                    new_end_date,
                    new_end_time
                )
            )

            if success:

                st.success(
                    f"Booking #{selected_id} "
                    "updated successfully!"
                )

            else:
                st.warning(
                    "Booking not found."
                )

        except (BookingConflictError, ValueError) as error:

            show_booking_error(error)

        except sqlite3.Error:

            st.error(
                "Database error while updating booking."
            )


# ==========================================
# 8. Cancel Booking
# ==========================================

def show_booking_cancel(connection):

    st.subheader("Cancel Booking")

    bookings = [
        item
        for item in get_all_bookings(connection)
        if item["status_name"] != "Cancelled"
    ]

    if not bookings:

        st.info(
            "No active bookings available to cancel."
        )
        return

    booking_map = {
        item["booking_id"]: item
        for item in bookings
    }

    selected_id = st.selectbox(
        "Select Booking to Cancel",
        options=list(booking_map),
        format_func=lambda value: (
            booking_label(booking_map[value])
        ),
        key="cancel_booking_id"
    )

    st.warning(
        "Cancellation keeps the booking record "
        "in the database and releases its time slot."
    )

    with st.form("cancel_booking_form"):

        confirmed = st.checkbox(
            "I confirm that I want to cancel this booking."
        )

        submitted = st.form_submit_button(
            "Cancel Booking",
            use_container_width=True
        )

    if submitted:

        if not confirmed:

            st.error(
                "Please confirm cancellation."
            )
            return

        try:

            result = cancel_booking(
                connection,
                selected_id
            )

            if result:

                st.success(
                    f"Booking #{selected_id} "
                    "cancelled successfully!"
                )

                st.info(
                    "The record is retained "
                    "for cancellation analysis."
                )

            else:

                st.warning(
                    "Booking not found "
                    "or already cancelled."
                )

        except sqlite3.Error:

            st.error(
                "Database error while cancelling booking."
            )


# ==========================================
# 9. Delete Booking
# ==========================================

def show_booking_delete(connection):

    st.subheader("Delete Booking")

    bookings = get_all_bookings(connection)

    if not bookings:

        st.info(
            "No bookings available to delete."
        )
        return

    booking_map = {
        item["booking_id"]: item
        for item in bookings
    }

    selected_id = st.selectbox(
        "Select Booking to Delete",
        options=list(booking_map),
        format_func=lambda value: (
            booking_label(booking_map[value])
        ),
        key="delete_booking_id"
    )

    st.error(
        "Permanent deletion removes the booking "
        "from the database and analytics."
    )

    with st.form("delete_booking_form"):

        confirmed = st.checkbox(
            "I understand that this action "
            "permanently deletes the record."
        )

        submitted = st.form_submit_button(
            "Permanently Delete Booking",
            use_container_width=True
        )

    if submitted:

        if not confirmed:

            st.error(
                "Please confirm permanent deletion."
            )
            return

        try:

            result = delete_booking(
                connection,
                selected_id
            )

            if result:

                st.success(
                    f"Booking #{selected_id} "
                    "deleted successfully!"
                )

            else:

                st.warning(
                    "Booking not found."
                )

        except sqlite3.Error:

            st.error(
                "Database error while deleting booking."
            )


# ==========================================
# 10. Booking Management Page
# ==========================================

def show_bookings(connection):

    st.header("Booking Management")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "View / Search",
        "Create",
        "Update",
        "Cancel",
        "Delete"
    ])

    with tab1:
        show_booking_search(connection)

    with tab2:
        show_booking_create(connection)

    with tab3:
        show_booking_update(connection)

    with tab4:
        show_booking_cancel(connection)

    with tab5:
        show_booking_delete(connection)


# ==========================================
# 11. Analytics Page
# ==========================================

def show_analytics(connection):

    st.header("Booking Analytics")

    popularity = get_resource_popularity(
        connection
    )

    busiest_days = get_busiest_days(
        connection
    )

    busiest_hours = get_busiest_hours(
        connection
    )

    trends = get_booking_trends(
        connection
    )

    summary = get_cancellation_summary(
        connection
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Bookings",
        summary["total_bookings"]
    )

    col2.metric(
        "Cancelled Bookings",
        summary["cancelled_bookings"]
    )

    col3.metric(
        "Cancellation Rate",
        f"{summary['cancellation_rate']:.1f}%"
    )

    st.divider()

    col4, col5 = st.columns(2)

    with col4:

        st.subheader("Resource Popularity")

        display_chart(
            create_resource_popularity_chart(
                popularity
            )
        )

    with col5:

        st.subheader("Busiest Hours")

        display_chart(
            create_busiest_hours_chart(
                busiest_hours
            )
        )

    col6, col7 = st.columns(2)

    with col6:

        st.subheader("Monthly Booking Trends")

        display_chart(
            create_booking_trends_chart(
                trends
            )
        )

    with col7:

        st.subheader("Cancellation Summary")

        display_chart(
            create_cancellation_chart(
                summary
            )
        )

    st.divider()

    st.subheader(
        "Busiest Booking Days"
    )

    if busiest_days:

        st.dataframe(
            pd.DataFrame(busiest_days),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No booking data available."
        )


# ==========================================
# 12. Main Application
# ==========================================

def main():

    st.title(
        "University Resource Booking System"
    )

    st.caption(
        "Learning Resource Management "
        "and Analytics Dashboard"
    )

    if not DATABASE_PATH.exists():

        st.error(
            "Database not found. "
            "Please initialise the database first."
        )

        st.stop()

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Users",
            "Resources",
            "Bookings",
            "Analytics"
        ]
    )
    connection = get_connection()

    try:

        if page == "Dashboard":
            show_dashboard(connection)

        elif page == "Users":
            show_users(connection)

        elif page == "Resources":
            show_resources(connection)

        elif page == "Bookings":
            show_bookings(connection)

        elif page == "Analytics":
            show_analytics(connection)

    except sqlite3.Error as error:

        st.error(
            f"Database error: {error}"
        )

    finally:

        connection.close()


if __name__ == "__main__":
    main()
