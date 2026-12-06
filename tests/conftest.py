"""Todos os testes gravam dados em arquivos temporários isolados."""

import pytest


@pytest.fixture(autouse=True)
def isolated_data_file(tmp_path, monkeypatch):
    monkeypatch.setenv("SAFEDOSE_DATA_FILE", str(tmp_path / "medications.json"))
