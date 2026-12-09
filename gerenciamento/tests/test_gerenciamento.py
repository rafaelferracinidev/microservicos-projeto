import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app  # noqa: E402
from app.config import TestingConfig  # noqa: E402
from database import db  # noqa: E402


@pytest.fixture
def client():
    app = create_app(TestingConfig)
    with app.app_context():
        yield app.test_client()
        db.drop_all()


def test_health(client):
    assert client.get("/api/health").get_json() == {"status": "ok"}


def test_crud_professor(client):
    resp = client.post("/api/professores/", json={"nome": "Ana", "idade": 40, "materia": "Matemática"})
    assert resp.status_code == 201
    pid = resp.get_json()["id"]
    assert client.get(f"/api/professores/{pid}").get_json()["nome"] == "Ana"
    client.put(f"/api/professores/{pid}", json={"materia": "Física"})
    assert client.get(f"/api/professores/{pid}").get_json()["materia"] == "Física"


def test_professor_inexistente_retorna_404(client):
    # Os serviços de reservas e atividades dependem deste 404 para validar IDs
    assert client.get("/api/professores/999").status_code == 404
    assert client.get("/api/turmas/999").status_code == 404


def test_swagger_disponivel(client):
    assert client.get("/apispec_1.json").status_code == 200
