from unittest.mock import Mock

import pytest

from clinic.services import ClinicService


def test_service_requires_booking_fields():
    database = Mock()
    factory = Mock()
    database.path = "mock.db"
    ClinicService._instances = {}
    service = ClinicService(database)
    service.repositories.appointments = Mock()

    with pytest.raises(ValueError):
        service.book_appointment({"patient_id": 1})


def test_register_patient_rejects_missing_values():
    database = Mock()
    database.path = "mock2.db"
    ClinicService._instances = {}
    service = ClinicService(database)

    with pytest.raises(ValueError):
        service.register_patient({"name": "", "phone": ""})
