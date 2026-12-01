import pytest

from app import crear_app
from entities.usuario import Usuario


@pytest.fixture
def client():
    app = crear_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def usuario_falso(monkeypatch):
    # Usuario simulado, no usa la base de datos
    ana = Usuario(nombre="Ana", email="ana@piratefy.test", id=1)

    def check_login_falso(email, password):
        if email == "ana@piratefy.test" and password == "password123":
            return ana
        return None

    monkeypatch.setattr(Usuario, "check_login", staticmethod(check_login_falso))
    monkeypatch.setattr(Usuario, "get_by_id", staticmethod(lambda id: ana if id == 1 else None))
    return ana


def iniciar_sesion(client):
    return client.post("/api/login", json={"email": "ana@piratefy.test", "password": "password123"})


def test_signin_page_shows_form(client):
    respuesta = client.get("/login")
    assert respuesta.status_code == 200
    assert b'id="user-email"' in respuesta.data
    assert b'id="user-password"' in respuesta.data
    assert b'id="btn-signin"' in respuesta.data


def test_signin_page_redirects_to_inicio_when_logged_in(client, usuario_falso):
    iniciar_sesion(client)

    respuesta = client.get("/login")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/inicio")


@pytest.mark.parametrize("datos", [
    {},
    {"email": "", "password": "password123"},
    {"email": "ana@piratefy.test", "password": ""},
    {"email": "   ", "password": "password123"},
])
def test_api_login_with_missing_fields_returns_400(client, datos):
    respuesta = client.post("/api/login", json=datos)
    assert respuesta.status_code == 400
    assert respuesta.get_json()["success"] is False


def test_api_login_without_json_returns_400(client):
    respuesta = client.post("/api/login", data="esto no es json")
    assert respuesta.status_code == 400


def test_api_login_with_wrong_password_returns_401(client, usuario_falso):
    respuesta = client.post("/api/login", json={"email": "ana@piratefy.test", "password": "mala"})
    assert respuesta.status_code == 401
    assert respuesta.get_json() == {
        "success": False,
        "message": "Los datos de acceso ingresados no son correctos."
    }


def test_api_login_ok_returns_200(client, usuario_falso):
    respuesta = iniciar_sesion(client)
    assert respuesta.status_code == 200
    assert respuesta.get_json()["success"] is True


def test_inicio_without_session_redirects_to_login(client):
    respuesta = client.get("/inicio")
    assert respuesta.status_code == 302
    assert "/login" in respuesta.headers["Location"]


def test_logout_without_session_redirects_to_login(client):
    respuesta = client.get("/logout")
    assert respuesta.status_code == 302
    assert "/login" in respuesta.headers["Location"]


def test_logout_closes_session(client, usuario_falso):
    iniciar_sesion(client)

    respuesta = client.get("/logout")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/login")

    # Sin sesión vuelve a mostrar el formulario
    assert client.get("/login").status_code == 200