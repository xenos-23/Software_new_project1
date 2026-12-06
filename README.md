# MediCare Clinic Management System

A full Software Development Lifecycle lab project for CSE 3206. MediCare manages clinic patients, doctors, appointments, prescriptions, departments and notifications through a responsive web interface.

## Functional Modules

1. Patient registration and search
2. Doctor and department directory
3. Appointment booking, conflict checking, confirmation and cancellation
4. Schedule and appointment dashboard
5. Prescription and medical-record management
6. Notification generation

## Technology Stack

- Python 3.14
- Flask
- SQLite
- HTML, CSS and JavaScript
- Pytest and pytest-cov
- GitHub Actions CI

## Run Locally

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Run Tests

```powershell
python -m pytest
```

## Project Documents

- [Requirements](docs/requirements.md)
- [Process model](docs/process-model.md)
- [UML class diagram](docs/uml.md)
- [Design patterns](docs/design-patterns.md)
- [UI prototype](docs/ui-prototype.md)
- [Testing report](docs/testing.md)
- [Learning log](docs/learning-log.md)
- [Reflection essay](docs/reflection-essay.md)

## Test-Driven Development and Mocks

The test suite specifies patient validation, conflict handling, prescription creation and appointment status behavior. A service test uses `unittest.mock.Mock` to isolate repository/database dependencies.

## New Tool/Technique

GitHub Actions is the self-directed tool. It automatically installs dependencies, runs tests and generates a coverage report on pushes and pull requests.

## Database

SQLite stores data persistently in `clinic.db`. The schema is initialized automatically. Delete `clinic.db` to recreate seed data.
