"""Regras de negócio compartilhadas pelo CLI e pela API."""

import re

from .storage import load_data, save_data

TIME_PATTERN = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d\Z")


class MedicationManager:
    def __init__(self):
        self.medications = load_data()

    def add_medication(self, name: str, time: str) -> dict:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("O nome do medicamento é obrigatório")
        if not isinstance(time, str) or not TIME_PATTERN.fullmatch(time):
            raise ValueError("O horário deve estar no formato HH:MM")

        medication = {"name": name.strip(), "time": time, "taken": False}
        self.medications.append(medication)
        save_data(self.medications)
        return medication

    def list_medications(self) -> list[dict]:
        return self.medications

    def get_medication(self, index: int) -> dict:
        if index < 0 or index >= len(self.medications):
            raise IndexError("Medicamento não encontrado")
        return self.medications[index]

    def mark_taken(self, index: int) -> dict:
        medication = self.get_medication(index)
        medication["taken"] = True
        save_data(self.medications)
        return medication
