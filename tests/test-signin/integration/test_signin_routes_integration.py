import pytest

from app import crear_app
from entities.usuario import Usuario
from persistence.db import get_db_connection


EMAIL_PRUEBA = "prueba.signin@piratefy.test"
PASSWORD_PRUEBA = "password123"


@pytest.fixture
def client():
    app = crear_app()
    app.config["TESTING"] = True
    return app.test_client()


def borrar_usuario_prueba():
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM usuarios WHERE email = %s", (EMAIL_PRUEBA,))
    connection.commit()
    cursor.close()
    connection.close()


@pytest.fixture
def usuario_registrado():
    # Se borra antes por si quedó de una prueba anterior
    borrar_usuario_prueba()
    assert Usuario.save("Usuario Prueba", EMAIL_PRUEBA, PASSWORD_PRUEBA)
    yield EMAIL_PRUEBA, PASSWORD_PRUEBA
    borrar_usuario_prueba()


def test_signin_with_real_user_opens_inicio_and_logout_closes_it(client, usuario_registrado):
    email, password = usuario_registrado

    respuesta = client.post("/api/login", json={"email": email, "password": password})
    assert respuesta.status_code == 200
    assert respuesta.get_json()["success"] is True

    # Con sesión entra al catálogo
    assert client.get("/inicio").status_code == 200

    client.get("/logout")

    # Sin sesión regresa al login
    respuesta = client.get("/inicio")
    assert respuesta.status_code == 302
    assert "/login" in respuesta.headers["Location"]


def test_api_login_with_wrong_password_real_user(client, usuario_registrado):
    email, _ = usuario_registrado

    respuesta = client.post("/api/login", json={"email": email, "password": "otra-clave"})
    assert respuesta.status_code == 401
    assert respuesta.get_json()["success"] is False


def test_api_login_with_unknown_email(client):
    respuesta = client.post("/api/login", json={"email": "nadie@piratefy.test", "password": "password123"})
    assert respuesta.status_code == 401