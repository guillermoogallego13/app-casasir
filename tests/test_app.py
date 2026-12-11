import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()


# --- Pruebas de ejemplo ---------------------------------------------------

def test_health_responde_200(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["status"] == "ok"


def test_portada_lista_herramientas(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Nmap" in r.get_data(as_text=True)


# --- CRUD -------------------------------------------------------------------

def test_crear_editar_y_borrar(client):
    r = client.post(
        "/nueva",
        data={"nombre": "Hydra", "categoria": "Contraseñas", "descripcion": "Fuerza bruta"},
        follow_redirects=True,
    )
    assert "Hydra" in r.get_data(as_text=True)

    r = client.post(
        "/editar/5",
        data={"nombre": "THC-Hydra", "categoria": "Contraseñas", "descripcion": ""},
        follow_redirects=True,
    )
    assert "THC-Hydra" in r.get_data(as_text=True)

    r = client.post("/borrar/5", follow_redirects=True)
    assert "<h2>THC-Hydra</h2>" not in r.get_data(as_text=True)


def test_formulario_invalido_da_400(client):
    r = client.post("/nueva", data={"nombre": "", "categoria": "Nada"})
    assert r.status_code == 400


def test_herramienta_inexistente_da_404(client):
    assert client.get("/editar/999").status_code == 404


# --- API ---------------------------------------------------------------------

def test_api_lista_herramientas(client):
    r = client.get("/api/herramientas")
    assert r.status_code == 200
    assert any(h["nombre"] == "Nmap" for h in r.get_json())


def test_api_herramienta_inexistente_da_404(client):
    assert client.get("/api/herramientas/999").status_code == 404
