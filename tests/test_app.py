import os
import tempfile

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    database_path = tmp_path / "test-clinic.db"
    application = create_app(str(database_path))
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()


def test_dashboard_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"MediCare" in response.data


def test_list_departments_and_doctors(client):
    departments = client.get("/api/departments")
    doctors = client.get("/api/doctors")
    assert departments.status_code == 200
    assert len(departments.get_json()) >= 5
    assert doctors.status_code == 200
    assert len(doctors.get_json()) >= 5


def test_register_patient_and_validate_missing_fields(client):
    response = client.post("/api/patients", json={"name": "Test Patient", "phone": "01700000000"})
    assert response.status_code == 201
    assert response.get_json()["name"] == "Test Patient"

    invalid = client.post("/api/patients", json={"name": "", "phone": ""})
    assert invalid.status_code == 400
    assert "required" in invalid.get_json()["error"].lower()


def test_booking_conflict_is_rejected(client):
    payload = {
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_date": "2026-12-07",
        "appointment_time": "09:30",
        "reason": "Test",
    }
    response = client.post("/api/appointments", json=payload)
    assert response.status_code == 400
    assert "already" in response.get_json()["error"]


def test_create_prescription(client):
    response = client.post(
        "/api/prescriptions",
        json={"patient_id": 1, "diagnosis": "Migraine", "medicines": "Paracetamol", "instructions": "Rest"},
    )
    assert response.status_code == 201
    assert response.get_json()["diagnosis"] == "Migraine"


def test_update_and_cancel_appointment(client):
    confirmed = client.patch("/api/appointments/1", json={"status": "Confirmed"})
    assert confirmed.status_code == 200
    assert confirmed.get_json()["status"] == "Confirmed"

    cancelled = client.delete("/api/appointments/1")
    assert cancelled.status_code == 200

    
def test_booking_in_the_past_is_rejected(client):
    payload = {
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_date": "2020-01-01",
        "appointment_time": "09:30",
        "reason": "Test",
    }
    response = client.post("/api/appointments", json=payload)
    assert response.status_code == 400
    assert "past" in response.get_json()["error"].lower()
