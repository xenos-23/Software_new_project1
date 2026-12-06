# Requirements Analysis

## Functional Requirements

| ID | Requirement | Module |
|---|---|---|
| FR-01 | The system shall register a patient with name and phone number. | Patient |
| FR-02 | The system shall search patients by name or phone. | Patient |
| FR-03 | The system shall list doctors and filter them by department. | Doctor Directory |
| FR-04 | The system shall book an appointment against a patient and doctor. | Appointment |
| FR-05 | The system shall prevent duplicate doctor/date/time bookings. | Appointment |
| FR-06 | The system shall confirm, complete or cancel an appointment. | Schedule |
| FR-07 | The dashboard shall summarize patients, doctors and appointments. | Dashboard |
| FR-08 | The system shall create and list prescriptions. | Prescription |
| FR-09 | The system shall generate an in-app notification for appointment events. | Notification |

## User Stories

- As a receptionist, I want to register a patient so that I can schedule future visits.
- As a receptionist, I want to filter doctors by department so that I can direct a patient quickly.
- As a receptionist, I want to detect booking conflicts so that doctors are not double-booked.
- As a patient administrator, I want to confirm or cancel appointments so that the schedule remains accurate.
- As a doctor, I want to add diagnoses and medicines so that medical records are available.

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Normal user actions shall respond within two seconds on a local deployment. |
| NFR-02 | The interface shall remain usable on desktop and mobile screen sizes. |
| NFR-03 | SQLite transactions shall make records persist across application restarts. |
| NFR-04 | Invalid input shall return a clear HTTP 400 error and a user-visible message. |
| NFR-05 | Repositories shall isolate data access from user-facing application logic. |
| NFR-06 | The system shall provide automated tests for core workflows. |
| NFR-07 | The source shall follow a modular package structure to support new modules. |
