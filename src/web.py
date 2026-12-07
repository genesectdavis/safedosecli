"""Interface HTML/CSS/JS servida pela mesma aplicação FastAPI.

O site é montado *depois* das rotas REST, mantendo /health, /docs,
/medications e /weather intactos.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

WEB_DIRECTORY = Path(__file__).resolve().parent.parent / "web"


def register_web(app: FastAPI) -> None:
    """Registra a interface estática na raiz da API."""
    app.mount("/", StaticFiles(directory=WEB_DIRECTORY, html=True), name="web")
