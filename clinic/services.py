from datetime import date

from .patterns import RepositoryFactory, AppointmentObserver, SingletonMeta


class ClinicService(metaclass=SingletonMeta):
    def __init__(self, database):
        self.database = database
        self.repositories = RepositoryFactory(database)
        self.observers = [AppointmentObserver(database)]

    def list_departments(self):
        return self.repositories.departments().list_all()

    def list_doctors(self, department=None):
        return self.repositories.doctors().list_all(department)

    def list_patients(self, search=None):
        return self.repositories.patients().list_all(search)

    def register_patient(self, payload):
        name = (payload.get("name") or "").strip()
        phone = (payload.get("phone") or "").strip()
        if not name or not phone:
            raise ValueError("Name and phone are required")
        return self.repositories.patients().create(payload)

    def list_appointments(self):
        return self.repositories.appointments().list_all()

    @staticmethod
    def _ensure_not_in_past(appointment_date):
        if date.fromisoformat(appointment_date) < date.today():
            raise ValueError("Appointment date cannot be in the past")

    def book_appointment(self, payload):
        required = ("patient_id", "doctor_id", "appointment_date", "appointment_time")
        if any(payload.get(field) in (None, "") for field in required):
            raise ValueError("Patient, doctor, date and time are required")
        if self.repositories.appointments().has_conflict(
            payload["doctor_id"], payload["appointment_date"], payload["appointment_time"]
        ):
            raise ValueError("This doctor already has an appointment at the selected time")
        self._ensure_not_in_past(payload["appointment_date"])
        appointment = self.repositories.appointments().create(payload)
        for observer in self.observers:
            observer.appointment_created(appointment)
        return appointment

    def update_appointment_status(self, appointment_id, status):
        allowed = {"Pending", "Confirmed", "Completed", "Cancelled"}
        if status not in allowed:
            raise ValueError("Invalid appointment status")
        result = self.repositories.appointments().update_status(appointment_id, status)
        if not result:
            raise ValueError("Appointment not found")
        for observer in self.observers:
            observer.appointment_status_changed(result)
        return result

    def cancel_appointment(self, appointment_id):
        result = self.repositories.appointments().update_status(appointment_id, "Cancelled")
        if not result:
            raise ValueError("Appointment not found")
        for observer in self.observers:
            observer.appointment_status_changed(result)
        return result

    def create_prescription(self, payload):
        if not payload.get("patient_id") or not payload.get("diagnosis") or not payload.get("medicines"):
            raise ValueError("Patient, diagnosis and medicines are required")
        return self.repositories.prescriptions().create(payload)

    def list_prescriptions(self):
        return self.repositories.prescriptions().list_all()

    def list_notifications(self):
        return self.repositories.notifications().list_all()

    def dashboard(self):
        connection = self.database.connect()
        return {
            "patients": connection.execute("SELECT COUNT(*) FROM patients").fetchone()[0],
            "doctors": connection.execute("SELECT COUNT(*) FROM doctors").fetchone()[0],
            "appointments": connection.execute(
                "SELECT COUNT(*) FROM appointments WHERE status != 'Cancelled'"
            ).fetchone()[0],
            "pending": connection.execute(
                "SELECT COUNT(*) FROM appointments WHERE status = 'Pending'"
            ).fetchone()[0],
            "recent": self.list_appointments()[:6],
            "departments": self.list_departments(),
        }