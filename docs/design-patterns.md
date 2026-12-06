# Design Patterns

## Factory Method / Repository Factory - Creational

**Problem:** The service should not construct concrete SQL repositories directly.
**Solution:** `RepositoryFactory` creates and returns repositories for departments, doctors, patients, appointments, prescriptions and notifications.
**Rejected alternative:** Direct repository construction throughout `ClinicService`, which would duplicate object creation and make testing more difficult.

## Singleton - Creational

**Problem:** One logical `ClinicService` should coordinate an application's database and observers.
**Solution:** `SingletonMeta` caches one service instance per database path.
**Rejected alternative:** Creating a new service on every request, which would lose a central coordination point and increase object lifecycle risk.

## Observer - Behavioral

**Problem:** Appointment changes should also create notifications.
**Solution:** `AppointmentObserver` receives successful create/status-change events and inserts notification records.
**Rejected alternative:** Embedding notification SQL in every appointment route, which would mix business logic and event side effects.

## Repository - Structural

**Problem:** SQLite SQL should not leak across Flask routes and dashboard code.
**Solution:** Concrete repository classes in `clinic/patterns.py` isolate CRUD and queries behind domain operations.
**Rejected alternative:** A single large database helper, which would become difficult to test and extend.
