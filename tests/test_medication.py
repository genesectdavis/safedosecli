import pytest

from src.medication import MedicationManager
from src.storage import load_data


def test_add_medication():
    manager = MedicationManager()
    manager.add_medication("Dipirona", "08:00")
    assert manager.list_medications()[0]["name"] == "Dipirona"


def test_invalid_medication():
    manager = MedicationManager()
    with pytest.raises(ValueError):
        manager.add_medication("", "08:00")


def test_invalid_time():
    manager = MedicationManager()
    with pytest.raises(ValueError):
        manager.add_medication("Exemplo", "25:70")


def test_mark_taken_invalid_index():
    manager = MedicationManager()
    with pytest.raises(IndexError):
        manager.mark_taken(0)


def test_persistence_and_mark_taken():
    manager = MedicationManager()
    manager.add_medication("Exemplo", "08:00")
    manager.mark_taken(0)
    assert load_data()[0]["taken"] is True
    assert MedicationManager().get_medication(0)["taken"] is True
