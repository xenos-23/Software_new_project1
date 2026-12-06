class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        key = (cls, getattr(args[0], "path", None)) if args else (cls, None)
        if key not in cls._instances:
            cls._instances[key] = super().__call__(*args, **kwargs)
        return cls._instances[key]


class RepositoryFactory:
    def __init__(self, database):
        self.database = database

    def departments(self):
        return DepartmentRepository(self.database)

    def doctors(self):
        return DoctorRepository(self.database)

    def patients(self):
        return PatientRepository(self.database)

    def appointments(self):
        return AppointmentRepository(self.database)

    def prescriptions(self):
        return PrescriptionRepository(self.database)

    def notifications(self):
        return NotificationRepository(self.database)


class DepartmentRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self):
        rows = self.database.connect().execute(
            "SELECT id, name FROM departments ORDER BY name"
        ).fetchall()
        return [dict(row) for row in rows]


class DoctorRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self, department=None):
        connection = self.database.connect()
        if department:
            rows = connection.execute(
                """
                SELECT d.id, d.name, d.specialty, d.room, d.schedule, d.available,
                       dep.name AS department
                FROM doctors d JOIN departments dep ON dep.id = d.department_id
                WHERE dep.name = ? ORDER BY d.name
                """,
                (department,),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT d.id, d.name, d.specialty, d.room, d.schedule, d.available,
                       dep.name AS department
                FROM doctors d JOIN departments dep ON dep.id = d.department_id
                ORDER BY d.name
                """
            ).fetchall()
        return [dict(row) for row in rows]


class PatientRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self, search=None):
        connection = self.database.connect()
        if search:
            rows = connection.execute(
                "SELECT * FROM patients WHERE name LIKE ? OR phone LIKE ? ORDER BY name",
                (f"%{search}%", f"%{search}%"),
            ).fetchall()
        else:
            rows = connection.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

    def create(self, payload):
        connection = self.database.connect()
        cursor = connection.execute(
            """
            INSERT INTO patients (name, phone, email, date_of_birth)
            VALUES (?, ?, ?, ?)
            """,
            (
                payload["name"].strip(),
                payload["phone"].strip(),
                payload.get("email", "").strip(),
                payload.get("date_of_birth") or None,
            ),
        )
        connection.commit()
        return dict(connection.execute("SELECT * FROM patients WHERE id = ?", (cursor.lastrowid,)).fetchone())


class AppointmentRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self):
        rows = self.database.connect().execute(
            """
            SELECT a.id, a.appointment_date, a.appointment_time, a.status, a.reason,
                   p.id AS patient_id, p.name AS patient,
                   d.id AS doctor_id, d.name AS doctor,
                   dep.name AS department
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            JOIN departments dep ON dep.id = d.department_id
            ORDER BY a.appointment_date DESC, a.appointment_time DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def has_conflict(self, doctor_id, appointment_date, appointment_time):
        row = self.database.connect().execute(
            """
            SELECT id FROM appointments
            WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
              AND status != 'Cancelled'
            """,
            (doctor_id, appointment_date, appointment_time),
        ).fetchone()
        return row is not None

    def create(self, payload):
        connection = self.database.connect()
        cursor = connection.execute(
            """
            INSERT INTO appointments
                (patient_id, doctor_id, appointment_date, appointment_time, reason)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload["patient_id"],
                payload["doctor_id"],
                payload["appointment_date"],
                payload["appointment_time"],
                payload.get("reason", "").strip(),
            ),
        )
        connection.commit()
        return dict(connection.execute(
            """
            SELECT a.id, a.appointment_date, a.appointment_time, a.status, a.reason,
                   a.patient_id, p.name AS patient, d.name AS doctor
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            WHERE a.id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone())

    def update_status(self, appointment_id, status):
        connection = self.database.connect()
        connection.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status, appointment_id),
        )
        connection.commit()
        row = connection.execute(
            """
            SELECT a.id, a.status, p.name AS patient, d.name AS doctor
            FROM appointments a
            JOIN patients p ON p.id = a.patient_id
            JOIN doctors d ON d.id = a.doctor_id
            WHERE a.id = ?
            """,
            (appointment_id,),
        ).fetchone()
        return dict(row) if row else None


class PrescriptionRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self):
        rows = self.database.connect().execute(
            """
            SELECT pr.id, pr.diagnosis, pr.medicines, pr.instructions, pr.created_at,
                   p.name AS patient
            FROM prescriptions pr JOIN patients p ON p.id = pr.patient_id
            ORDER BY pr.created_at DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]

    def create(self, payload):
        connection = self.database.connect()
        cursor = connection.execute(
            """
            INSERT INTO prescriptions
                (appointment_id, patient_id, diagnosis, medicines, instructions)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payload.get("appointment_id") or None,
                payload["patient_id"],
                payload["diagnosis"].strip(),
                payload["medicines"].strip(),
                payload.get("instructions", "").strip(),
            ),
        )
        connection.commit()
        row = connection.execute(
            """
            SELECT pr.*, p.name AS patient
            FROM prescriptions pr JOIN patients p ON p.id = pr.patient_id
            WHERE pr.id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
        return dict(row)


class NotificationRepository:
    def __init__(self, database):
        self.database = database

    def list_all(self):
        rows = self.database.connect().execute(
            """
            SELECT n.*, p.name AS patient
            FROM notifications n LEFT JOIN patients p ON p.id = n.patient_id
            ORDER BY n.created_at DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]


class AppointmentObserver:
    def __init__(self, database):
        self.database = database

    def appointment_created(self, appointment):
        connection = self.database.connect()
        connection.execute(
            """
            INSERT INTO notifications (patient_id, title, message)
            SELECT id, 'Appointment request received',
                   'Your appointment request has been submitted successfully.'
            FROM patients WHERE id = ?
            """,
            (appointment.get("patient_id"),),
        )
        connection.commit()

    def appointment_status_changed(self, appointment):
        connection = self.database.connect()
        connection.execute(
            """
            INSERT INTO notifications (patient_id, title, message)
            SELECT id, 'Appointment status updated',
                   'Your appointment is now ' || ? || '.'
            FROM patients
            WHERE id = (SELECT patient_id FROM appointments WHERE id = ?)
            """,
            (appointment["status"], appointment["id"]),
        )
        connection.commit()
