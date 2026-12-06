# UML Diagrams

## Class Diagram

```mermaid
classDiagram
    class FlaskApp
    class Database
    class ClinicService
    class RepositoryFactory
    class AppointmentRepository
    class PatientRepository
    class DoctorRepository
    class PrescriptionRepository
    class AppointmentObserver

    FlaskApp --> ClinicService
    ClinicService --> Database
    ClinicService --> RepositoryFactory
    ClinicService --> AppointmentObserver
    RepositoryFactory --> AppointmentRepository
    RepositoryFactory --> PatientRepository
    RepositoryFactory --> DoctorRepository
    RepositoryFactory --> PrescriptionRepository
    AppointmentRepository --> Database
    PatientRepository --> Database
    DoctorRepository --> Database
    PrescriptionRepository --> Database
    AppointmentObserver --> Database
```

## Appointment Use Case

```mermaid
sequenceDiagram
    actor Receptionist
    participant UI
    participant ClinicService
    participant AppointmentRepository
    participant AppointmentObserver
    Receptionist->>UI: Submit appointment form
    UI->>ClinicService: POST /api/appointments
    ClinicService->>AppointmentRepository: has_conflict(...)
    AppointmentRepository-->>ClinicService: No conflict
    ClinicService->>AppointmentRepository: create(...)
    ClinicService->>AppointmentObserver: appointment_created(...)
    AppointmentObserver-->>UI: Notification created
    UI-->>Receptionist: Success message
```
