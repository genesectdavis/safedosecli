"""Consulta opcional à Open-Meteo (sem chave de API)."""

import requests


def get_weather():
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=-23.55&longitude=-46.63&current_weather=true"
    )

    response = requests.get(url, timeout=10)
    if response.status_code != 200:
        raise RuntimeError("Erro ao consultar a API meteorológica")

    data = response.json()
    return data["current_weather"]["temperature"]
