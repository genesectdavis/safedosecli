"""API REST do SafeDose, reutilizando a lógica do projeto CLI."""

import logging
from pathlib import Path
from typing import Annotated

import requests
from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from .medication import MedicationManager
from .weather import get_weather
from .web import register_web

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("safedose")
VERSION = (Path(__file__).resolve().parent.parent / "VERSION").read_text(
    encoding="utf-8"
).strip()

app = FastAPI(
    title="SafeDose API",
    version=VERSION,
    description="API demonstrativa para gerenciamento de horários de medicamentos.",
)


class MedicationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    time: str = Field(pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")


class MedicationRead(BaseModel):
    id: int
    name: str
    time: str
    taken: bool


def get_manager() -> MedicationManager:
    return MedicationManager()


def as_read(index: int, medication: dict) -> MedicationRead:
    return MedicationRead(id=index, **medication)


@app.get("/health")
def health():
    return {"status": "ok", "service": "SafeDose API", "version": VERSION}


@app.get("/medications", response_model=list[MedicationRead])
def list_medications(manager: Annotated[MedicationManager, Depends(get_manager)]):
    return [
        as_read(index, med)
        for index, med in enumerate(manager.list_medications())
    ]


@app.get("/medications/{medication_id}", response_model=MedicationRead)
def get_medication(
    medication_id: int, manager: Annotated[MedicationManager, Depends(get_manager)]
):
    try:
        return as_read(medication_id, manager.get_medication(medication_id))
    except IndexError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post(
    "/medications", response_model=MedicationRead, status_code=status.HTTP_201_CREATED
)
def create_medication(
    payload: MedicationCreate, manager: Annotated[MedicationManager, Depends(get_manager)]
):
    try:
        medication = manager.add_medication(payload.name, payload.time)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    medication_id = len(manager.list_medications()) - 1
    logger.info("Medicamento cadastrado com índice %s", medication_id)
    return as_read(medication_id, medication)


@app.patch("/medications/{medication_id}/taken", response_model=MedicationRead)
def mark_medication_taken(
    medication_id: int, manager: Annotated[MedicationManager, Depends(get_manager)]
):
    try:
        medication = manager.mark_taken(medication_id)
    except IndexError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    logger.info("Medicamento de índice %s marcado como tomado", medication_id)
    return as_read(medication_id, medication)


@app.get("/weather")
def weather():
    try:
        temperature = get_weather()
        return {"temperature_celsius": temperature}
    except (requests.RequestException, RuntimeError, KeyError, ValueError) as exc:
        logger.warning("Não foi possível consultar o clima: %s", exc)
        raise HTTPException(status_code=503, detail="Serviço meteorológico indisponível") from exc


# Interface registrada após os endpoints REST.
register_web(app)
