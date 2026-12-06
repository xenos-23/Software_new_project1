import sqlite3
from pathlib import Path


class Database:
    def __init__(self, path):
        self.path = str(path)
        self.connection = None

    def connect(self):
        if self.connection is None:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            self.connection = sqlite3.connect(self.path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        return self.connection

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def initialize(self):
        connection = self.connect()
        connection.executescript(
            """
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department_id INTEGER NOT NULL,
                specialty TEXT NOT NULL,
                room TEXT NOT NULL,
                schedule TEXT NOT NULL,
                available INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (department_id) REFERENCES departments(id)
            );
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                date_of_birth TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                reason TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id),
                FOREIGN KEY (doctor_id) REFERENCES doctors(id)
            );
            CREATE TABLE IF NOT EXISTS prescriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER,
                patient_id INTEGER NOT NULL,
                diagnosis TEXT NOT NULL,
                medicines TEXT NOT NULL,
                instructions TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id),
                FOREIGN KEY (patient_id) REFERENCES patients(id)
            );
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                read INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES patients(id)
            );
            """
        )
        if connection.execute("SELECT COUNT(*) FROM departments").fetchone()[0] == 0:
            connection.executescript(
                """
                INSERT INTO departments (name) VALUES
                    ('Cardiology'), ('Neurology'), ('Orthopedics'), ('Pediatrics'), ('Dermatology');
                INSERT INTO doctors (name, department_id, specialty, room, schedule) VALUES
                    ('Dr. Sarah Ahmed', 1, 'Interventional Cardiologist', 'Room 201', 'Sun-Thu, 9:00 AM'),
                    ('Dr. Rahim Khan', 2, 'Neurologist', 'Room 305', 'Sun-Thu, 10:00 AM'),
                    ('Dr. Nadia Islam', 3, 'Orthopedic Surgeon', 'Room 112', 'Sat-Thu, 11:00 AM'),
                    ('Dr. Farhan Chowdhury', 4, 'Pediatric Consultant', 'Room 208', 'Sun-Thu, 8:30 AM'),
                    ('Dr. Tasnim Jahan', 5, 'Dermatologist', 'Room 410', 'Mon-Fri, 2:00 PM');
                INSERT INTO patients (name, phone, email, date_of_birth) VALUES
                    ('Ayesha Rahman', '01712345678', 'ayesha@example.com', '1998-04-12'),
                    ('Mahir Hasan', '01812345678', 'mahir@example.com', '1995-09-20');
                INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, status, reason) VALUES
                    (1, 1, '2026-12-07', '09:30', 'Confirmed', 'Routine heart checkup'),
                    (2, 4, '2026-12-07', '10:15', 'Pending', 'Child fever'),
                    (1, 3, '2026-12-08', '11:00', 'Completed', 'Knee pain');
                INSERT INTO notifications (patient_id, title, message) VALUES
                    (1, 'Appointment confirmed', 'Your appointment with Dr. Sarah Ahmed is confirmed.');
                """
            )
        connection.commit()
