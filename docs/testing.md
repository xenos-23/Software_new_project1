# Testing Report

## Strategy

Pytest verifies route behavior and the in-memory application/database contract. Unit tests isolate `ClinicService` dependencies using `Mock` objects.

Test groups:

- HTTP dashboard and API smoke tests
- Department and doctor data
- Patient validation
- Appointment conflict handling
- Prescription creation
- Appointment confirmation and cancellation
- Mocked service validation

Run:

```powershell
python -m pytest
```

The `pytest.ini` configuration enables branch coverage reports for `clinic` and `app`.

## TDD Example

The booking test first specifies that an existing doctor/date/time combination must return HTTP 400. It was implemented through `AppointmentRepository.has_conflict` and the service's `ValueError` handling.
