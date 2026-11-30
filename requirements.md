# University Resource Booking Management System

## 1. Project Overview

The university aims to improve the management and utilisation of campus learning resources. Currently, different departments manage bookings separately, making it difficult to monitor resource demand, prevent booking conflicts and identify underused facilities.

This project aims to develop a Python-based prototype that allows authorised users to manage resource bookings and analyse resource usage.

## 2. Project Objectives

- Develop a centralised system for managing university learning resources.
- Allow authorised users to create, view, update and delete booking records.
- Reduce booking conflicts.
- Support searching and filtering of booking information.
- Provide analytics and visualisations to support resource planning.
- Demonstrate database integration, software engineering principles and automated testing.

## 3. Functional Requirements

| ID | Requirement | Description |
|---|---|---|
| FR1 | User Management | Store and retrieve student and staff information. |
| FR2 | Resource Management | Store and manage information about available learning resources. |
| FR3 | Booking Management | Allow authorised users to create, view, update and delete bookings. |
| FR4 | Booking Conflict Detection | Detect overlapping bookings for the same resource and prevent conflicts according to agreed rules. |
| FR5 | Search and Filtering | Search bookings by resource, user, date, department or booking status. |
| FR6 | Booking Status Management | Record and update booking statuses, such as Pending, Confirmed and Cancelled. |
| FR7 | Data Analytics | Analyse resource popularity, busiest periods, cancellations and resource utilisation. |
| FR8 | Data Visualisation | Display statistical results using appropriate charts. |

## 4. Non-Functional Requirements

| ID | Requirement | Description |
|---|---|---|
| NFR1 | Usability | The system should provide a clear and easy-to-use interface. |
| NFR2 | Reliability | Invalid booking information should be rejected with meaningful feedback. |
| NFR3 | Data Integrity | The database should use primary keys, foreign keys and appropriate constraints. |
| NFR4 | Maintainability | Python code should be modular, readable and organised by responsibility. |
| NFR5 | Privacy | Personal information should be handled appropriately and access to sensitive records should be restricted. |
| NFR6 | Testability | Core functions and database operations should be supported by automated tests. |

## 5. Key Stakeholders

### 5.1 Learning Resources Manager

The manager is interested in:

- Understanding demand for learning resources.
- Identifying popular and underused resources.
- Detecting booking conflicts.
- Generating reports for future resource planning.
- Accessing clear and reliable statistical information.

### 5.2 Student Services Representative

The representative is interested in:

- Ensuring fair access to university resources.
- Helping students identify available learning spaces.
- Understanding busy periods and resource demand.
- Protecting students' personal information.
- Improving usability and accessibility.

## 6. Proposed Technology

- Programming Language: Python 3
- Database: SQLite
- User Interface: Streamlit
- Data Analysis: Pandas
- Visualisation: Matplotlib
- Automated Testing: pytest
- Version Control: Git

## 7. Development Methodology

The project will use Iterative Development combined with Test-Driven Development (TDD).

The planned iterations are:

1. Requirements analysis and database foundation.
2. Core booking functionality and conflict detection.
3. User interface, analytics and visualisation.
4. Integration, testing, evaluation and presentation.

## 8. Assumptions to Validate

The following are proposed design assumptions rather than confirmed stakeholder requirements:

- Students and staff may have different permissions.
- Booking conflicts occur when active bookings for the same exclusive resource overlap.
- Cancelled bookings do not block resource availability.
- The system may use sample student and booking records for demonstration.
- A resource utilisation metric will require an agreed definition of available booking hours.

These assumptions should be refined after the mock stakeholder interviews.

## 9. Initial Acceptance Criteria

- Authorised users can create and manage valid booking records.
- The system rejects invalid booking times.
- Booking conflict rules are enforced.
- Users can search and filter stored booking records.
- The system produces useful analytical summaries and charts.
- Core operations pass automated tests.
- The application can be demonstrated successfully.