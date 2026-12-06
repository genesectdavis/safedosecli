from unittest.mock import Mock

import pytest

from src.weather import get_weather


def test_weather_api(monkeypatch):
    response = Mock(status_code=200)
    response.json.return_value = {"current_weather": {"temperature": 25.5}}
    monkeypatch.setattr("src.weather.requests.get", lambda url, timeout: response)
    assert get_weather() == 25.5


def test_weather_error(monkeypatch):
    response = Mock(status_code=503)
    monkeypatch.setattr("src.weather.requests.get", lambda url, timeout: response)
    with pytest.raises(RuntimeError):
        get_weather()
