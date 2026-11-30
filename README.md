# University Resource Booking System

**WM9QF-15 Programming for Artificial Intelligence — Group Assessment**

A Python-based university learning resource booking system that supports user registration, resource management, booking operations, data analysis and visualisation.

The application uses **SQLite** for data storage, **Streamlit** for the user interface, **Pandas** for data processing and **Matplotlib** for visualisation.

## 1. Project Overview

Universities provide shared learning resources such as study rooms, computer laboratories and specialist equipment. Managing these resources requires accurate booking records, clear availability information and a reliable way to prevent conflicting reservations.

This project demonstrates a resource booking application that allows users to manage bookings and explore resource usage through an interactive dashboard.

The system combines database management, booking validation, automated testing and data visualisation within a single Python application.

## 2. Main Features

### User Management

- Register students and staff.
- View registered users.
- Update user names, email addresses and roles.
- Prevent duplicate email registrations.
- Validate user roles.

### Resource Management

- View learning resources, including their type, location and capacity.
- Add new resources.
- Update resource details.
- Change resource availability.
- Prevent unavailable resources from being selected for new bookings.
- Validate resource capacity.

### Booking Management

- Create bookings for registered users.
- View and search booking records.
- Filter bookings by user, resource, status and date.
- Update existing booking times.
- Cancel bookings while retaining their records.
- Permanently delete bookings.
- Detect overlapping bookings for the same resource.
- Reject invalid booking time ranges.
- Allow adjacent bookings when their time slots do not overlap.

Bookings are initially created with a **Pending** status. The database also supports **Confirmed** and **Cancelled** statuses.

### Analytics and Visualisation

The analytics dashboard provides:

1. **Resource Popularity:** Comparison of booking numbers across learning resources.
2. **Busiest Hours:** Identification of frequently booked start times.
3. **Monthly Booking Trends:** Analysis of booking activity over time.
4. **Cancellation Summary:** Overview of cancelled bookings and cancellation rates.

Cancelled bookings are excluded from the active booking statistics where appropriate.

The application also handles empty datasets.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| SQLite | Relational database |
| Streamlit | Interactive web interface |
| Pandas | Data processing and analysis |
| Matplotlib | Charts and visualisation |
| Pytest | Automated software testing |
| Git | Version control |
| GitHub | Repository hosting and collaboration |

The application was developed and tested using Python 3.12 on Windows.

## 4. Project Structure

```text
WM9QF_Project/
│
├── app.py                  # Streamlit application
├── database.py             # Database connection and user/resource operations
├── booking_service.py      # Booking logic and validation
├── analytics.py            # Booking analytics
├── visualisation.py        # Chart generation
├── schema.sql              # SQLite database schema
├── seed_demo.py            # Demonstration data generator
├── requirements.txt        # Python dependencies
├── requirements.md         # Project requirements
├── README.md               # Project documentation
├── .gitignore              # Git exclusions
│
├── tests/                  # Automated tests
├── pictures/               # Development and testing evidence
└── docs/                   # Additional documentation
```

The SQLite database file (`university_booking.db`) is created locally and is excluded from version control.

## 5. Database Design

The system uses a relational database containing five main tables.

| Table | Description |
|---|---|
| departments | Stores university departments |
| users | Stores registered students and staff |
| resources | Stores learning resources and availability |
| booking_statuses | Stores booking status categories |
| bookings | Stores reservations and associated records |

### Relationships

- Each user can be associated with a department.
- Each user can create multiple bookings.
- Each resource can have multiple bookings at different times.
- Each booking is associated with a user, resource and booking status.

Primary keys and foreign keys are used to maintain relationships between tables.

Database constraints are used to enforce data integrity, including valid user roles, positive resource capacities and valid booking time ranges.

## 6. Installation and Setup

### Prerequisites

- Python 3.12 or another compatible Python 3 version
- Git
- A terminal such as PowerShell or the PyCharm Terminal

### Step 1: Clone the repository

```bash
git clone https://github.com/ownperwang-beep/WM9QF-University-Booking-System.git
cd WM9QF-University-Booking-System
```

Access to the private GitHub repository is required.

### Step 2: Create a virtual environment

On Windows:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

This installs the packages required by the application.

### Step 4: Initialise the database

```powershell
python database.py
```

This initialises the SQLite database using the tables defined in `schema.sql`.

### Step 5: Generate demonstration data

```powershell
python seed_demo.py
```

The demonstration dataset includes example users, learning resources and booking records.

### Step 6: Run the application

```powershell
python -m streamlit run app.py
```

Streamlit normally opens the application in a browser at:

```text
http://localhost:8501
```

## 7. Using the Application

### Dashboard

The dashboard displays an overview of the database, including:

- Total resources
- Registered users
- Total bookings
- Cancellation rate
- Recent booking records

### Users

The User Management section allows users to view, register and update user information.

### Resources

The Resource Management section allows users to view, add and update learning resources.

### Bookings

The Booking Management section provides five main operations:

- **View / Search:** Find existing bookings using filters.
- **Create:** Add a new booking.
- **Update:** Change the time of an existing booking.
- **Cancel:** Cancel a booking and preserve its record.
- **Delete:** Permanently remove a booking record.

Booking operations include validation to prevent conflicting reservations and invalid time ranges.

### Analytics

The Analytics section provides charts showing resource popularity, busiest hours, booking trends and cancellation statistics.

## 8. Testing

Automated tests are implemented using **Pytest**.

The test suite covers:

- Database initialisation and constraints
- User registration and validation
- Resource creation and validation
- Booking creation and conflict detection
- Booking retrieval and searching
- Booking updates
- Booking cancellation and deletion
- Data analysis and empty-dataset handling
- Chart generation

To execute all automated tests:

```powershell
python -m pytest tests/ -v
```

**Latest recorded result:** 60 tests passed.

The latest recorded test run completed successfully without failing tests. This result describes the tested version and does not guarantee that future changes will remain error-free.

### Test-Driven Development

The project uses a Test-Driven Development (TDD) approach for selected features.

The development cycle follows:

1. **Red:** Write a test for a new requirement and observe the initial failure.
2. **Green:** Implement the feature and make the test pass.
3. **Refactor:** Improve the implementation while preserving the expected behaviour.

This approach helps validate booking rules, database operations and analytics functions.

## 9. Development Approach

The project follows an **Iterative Development** approach supported by automated testing.

The development work is organised into four main stages:

| Iteration | Focus |
|---|---|
| 1 | Database design and initial setup |
| 2 | User, resource and booking functionality |
| 3 | Analytics, visualisation and Streamlit interface |
| 4 | Integration, testing, documentation and evaluation |

Each iteration introduces additional functionality and supports validation before further development.

The approach provides flexibility for responding to problems discovered through testing.

## 10. Version Control

Git is used to manage source code changes, while GitHub hosts the project repository.

Repository:

https://github.com/ownperwang-beep/WM9QF-University-Booking-System

The repository includes application source code, database schema, test scripts, demonstration-data generation and supporting documentation.

Local virtual environments, database files and sensitive configuration files are excluded using `.gitignore`.

## 11. Data Privacy and Limitations

The application uses synthetic demonstration data for development and testing.

Personal information should be handled carefully in any real deployment. The demonstration system does not provide a complete production-ready security framework.

Current limitations include:

- A local SQLite database rather than a centrally hosted database.
- Limited authentication and access-control functionality.
- Demonstration data rather than a live university booking service.
- Further scalability and security testing would be necessary before production deployment.

Potential future improvements include user authentication, role-based permissions, administrative approval workflows and multi-user deployment.

## 12. Running the Project Locally

For an existing installation, the main commands are:

```powershell
python -m pytest tests/ -v
python -m streamlit run app.py
```

To populate a fresh database with sample records:

```powershell
python database.py
python seed_demo.py
```

## 13. Academic Context

This application was developed for the WM9QF-15 Programming for Artificial Intelligence group assessment at the University of Warwick.

The project demonstrates Python programming, relational database design, software testing, software development lifecycle practices and data visualisation.

The repository contains technical implementation material. Group contributions, stakeholder discussions, design decisions and critical reflection should be documented separately using accurate records of the work undertaken.

AI-assisted development support should be disclosed in accordance with the assessment's AI-use requirements.

## 14. Project Status

The system has an implemented Python/SQLite backend, a Streamlit interface, booking management operations and an analytics dashboard.

The most recent recorded automated test suite completed with **60 passing tests**.

Further documentation, review and presentation preparation are part of the remaining coursework activities.