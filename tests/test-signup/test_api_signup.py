import pytest

from app import app
from entities.usuario import Usuario


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def usuario_falso(monkeypatch):
    """Reemplaza check_email_exists y save de Usuario para no tocar la base de datos.
    Regresa una lista con los datos con los que se llamó a save."""
    def _usuario_falso(existe=False, guardado=True):
        guardados = []

        def fake_save(nombre, email, password):
            guardados.append((nombre, email, password))
            return guardado

        monkeypatch.setattr(Usuario, "check_email_exists", staticmethod(lambda email: existe))
        monkeypatch.setattr(Usuario, "save", staticmethod(fake_save))
        return guardados

    return _usuario_falso


def test_signup_correcto(client, usuario_falso):
    """Con datos válidos crea la cuenta y responde 201"""
    guardados = usuario_falso()

    respuesta = client.post("/api/signup", json={
        "nombre": "Jose", "email": "jose@mail.com", "password": "secreta123"
    })

    assert respuesta.status_code == 201
    assert respuesta.get_json()["success"] is True
    assert guardados == [("Jose", "jose@mail.com", "secreta123")]


def test_signup_recorta_espacios(client, usuario_falso):
    """El nombre y el correo se guardan sin espacios al inicio ni al final"""
    guardados = usuario_falso()

    client.post("/api/signup", json={
        "nombre": "  Jose  ", "email": "  jose@mail.com  ", "password": "secreta123"
    })

    assert guardados == [("Jose", "jose@mail.com", "secreta123")]


def test_signup_correo_repetido(client, usuario_falso):
    """Si el correo ya existe responde 409 y no guarda nada"""
    guardados = usuario_falso(existe=True)

    respuesta = client.post("/api/signup", json={
        "nombre": "Jose", "email": "jose@mail.com", "password": "secreta123"
    })

    assert respuesta.status_code == 409
    assert respuesta.get_json()["success"] is False
    assert guardados == []