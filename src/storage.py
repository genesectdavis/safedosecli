"""Persistência JSON simples para demonstração e uso local."""

import json
import os
from pathlib import Path

DEFAULT_DATA_FILE = Path(__file__).resolve().parent.parent / "data.json"


def get_data_file() -> Path:
    """Permite mudar o armazenamento sem modificar o código da aplicação."""
    return Path(os.environ.get("SAFEDOSE_DATA_FILE", str(DEFAULT_DATA_FILE)))


def load_data() -> list[dict]:
    path = get_data_file()
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data: list[dict]) -> None:
    path = get_data_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
