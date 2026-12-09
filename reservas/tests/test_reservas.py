import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.controllers import reservas as controller  # noqa: E402
from run import create_app  # noqa: E402


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def gerenciamento_responde(monkeypatch, status):
    monkeypatch.setattr(controller.requests, "get", lambda url, timeout: FakeResponse(status))


RESERVA = {"turma_id": 1, "descricao": "Laboratório 3", "data_reserva": "2026-03-10"}


def test_cria_reserva_quando_turma_existe(client, monkeypatch):
    gerenciamento_responde(monkeypatch, 200)
    resp = client.post("/api/reservas", json=RESERVA)
    assert resp.status_code == 201
    assert resp.get_json()["data_reserva"] == "2026-03-10"


def test_recusa_turma_inexistente(client, monkeypatch):
    gerenciamento_responde(monkeypatch, 404)
    assert client.post("/api/reservas", json=RESERVA).status_code == 404


def test_gerenciamento_fora_do_ar_retorna_503(client, monkeypatch):
    def fora_do_ar(url, timeout):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(controller.requests, "get", fora_do_ar)
    assert client.post("/api/reservas", json=RESERVA).status_code == 503


def test_valida_payload(client):
    assert client.post("/api/reservas", json={"descricao": "sem turma"}).status_code == 400
