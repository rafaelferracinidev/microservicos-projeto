import os
import sys

import pytest
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.controllers import atividades as controller  # noqa: E402
from run import create_app  # noqa: E402


class FakeResponse:
    def __init__(self, status_code):
        self.status_code = status_code


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


ATIVIDADE = {"turma_id": 1, "professor_id": 2, "descricao": "Prova bimestral", "nota": 8.5}


def test_cria_atividade_quando_ids_existem(client, monkeypatch):
    monkeypatch.setattr(controller.requests, "get", lambda url, timeout: FakeResponse(200))
    resp = client.post("/api/atividades", json=ATIVIDADE)
    assert resp.status_code == 201
    assert client.get("/api/atividades").get_json()[0]["descricao"] == "Prova bimestral"


def test_recusa_professor_inexistente(client, monkeypatch):
    def resposta(url, timeout):
        return FakeResponse(404 if "/professores/" in url else 200)

    monkeypatch.setattr(controller.requests, "get", resposta)
    assert client.post("/api/atividades", json=ATIVIDADE).status_code == 404


def test_gerenciamento_fora_do_ar_retorna_503(client, monkeypatch):
    def fora_do_ar(url, timeout):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(controller.requests, "get", fora_do_ar)
    assert client.post("/api/atividades", json=ATIVIDADE).status_code == 503
