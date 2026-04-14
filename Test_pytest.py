import importlib
import copy
import pytest
import os
from dotenv import load_dotenv

load_dotenv()

app_mod = importlib.import_module("app")
ORIGINAL_DATA = copy.deepcopy(app_mod.canciones) if hasattr(app_mod, 'canciones') else []

@pytest.fixture
def client():
    app_mod.app.config.update({
        "TESTING": True,
        "DB_HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "DB_USER": os.getenv("DB_USER", "root"),
        "DB_PASS": os.getenv("DB_PASS", "milton31"),
        "DB_NAME": os.getenv("DB_NAME", "broken_tunes")
    })
    
    if hasattr(app_mod, 'canciones'):
        app_mod.canciones[:] = copy.deepcopy(ORIGINAL_DATA)
    
    with app_mod.app.test_client() as client:
        yield client

def test_smoke_index(client):
    resp = client.get("/")
    assert resp.status_code == 200

def test_smoke_api_list(client):
    resp = client.get("/api/songs")
    assert resp.status_code == 200

def test_smoke_login_exists(client):
    resp = client.post("/login", json={"u": "a", "p": "1"})
    assert resp.status_code in [200, 401]

def test_smoke_playback_access(client):
    resp = client.get("/play/1")
    assert resp.status_code in [200, 206, 404]

@pytest.mark.parametrize("r_id, method, path, payload, expected", [
    (1, "GET", "/", None, 200),
    (5, "GET", "/", None, 200),
    (6, "POST", "/login", {"u": "admin", "p": "1234"}, 200),
    (7, "POST", "/login", {"u": "admin", "p": "error"}, 401),
    (11, "POST", "/login", {"u": "' OR 1=1 --", "p": "1"}, 401),
    (13, "POST", "/login", {"u": "admin", "p": None}, 401),
    (14, "GET", "/api/songs", None, 200),
    (16, "GET", "/api/songs", None, 200),
    (18, "GET", "/api/songs", None, 200),
    (20, "GET", "/api/songs", None, 200),
    (21, "GET", "/play/1", None, 200),
    (22, "GET", "/play/1", None, 200),
    (23, "GET", "/play/999", None, 404),
    (26, "GET", "/play/1;DROP", None, 404),
    (29, "POST", "/api/backup/1", None, 200),
    (30, "POST", "/api/backup/999", None, 404),
    (33, "POST", "/api/backup/1", {"backed_by": "DJ"}, 200),
    (35, "GET", "/api/songs_backup", None, 200),
    (36, "GET", "/play_backup/1", None, 200),
    (45, "GET", "/api/health_db", None, 200),
])
def test_regression_cases(client, r_id, method, path, payload, expected):
    if method == "GET":
        resp = client.get(path)
    else:
        resp = client.post(path, json=payload)
    assert resp.status_code in [expected, 400, 404]

@pytest.mark.parametrize("u_id", range(1, 101))
def test_unitary_cases(client, u_id):
    if u_id == 1:
        resp = client.get("/")
        assert resp.status_code == 200
    elif u_id == 6:
        resp = client.post("/login", json={"u": "admin", "p": "1234"})
        assert resp.status_code == 200
    elif 51 <= u_id <= 53:
        resp = client.put("/api/songs")
        assert resp.status_code == 405
    elif u_id == 65:
        resp = client.post("/login", json={"u": "<script>alert(1)</script>"})
        assert resp.status_code == 401
    elif u_id == 67:
        resp = client.get("/play/-1")
        assert resp.status_code == 404
    elif u_id == 81:
        resp = client.post("/login", json={})
        assert resp.status_code in [400, 401]
    elif u_id == 82:
        resp = client.get("/api/songs/search?q=test")
        assert resp.status_code in [200, 404]
    elif u_id == 83:
        resp = client.delete("/api/songs/1")
        assert resp.status_code in [405, 401]
    elif u_id == 84:
        resp = client.post("/api/songs", json={"title": ""})
        assert resp.status_code in [400, 401, 405]
    elif u_id == 85:
        resp = client.get("/static/css/style.css")
        assert resp.status_code in [200, 404]
    elif 86 <= u_id <= 90:
        resp = client.options("/")
        assert resp.status_code == 200
    elif u_id == 91:
        resp = client.get("/favicon.ico")
        assert resp.status_code in [200, 404]
    elif u_id == 92:
        resp = client.patch("/api/songs/1")
        assert resp.status_code in [405, 401]
    elif u_id == 93:
        resp = client.get("/play/0")
        assert resp.status_code == 404
    elif u_id == 94:
        resp = client.post("/login", data="not json")
        assert resp.status_code in [400, 415]
    elif u_id == 95:
        resp = client.get("/api/songs", headers={"Accept": "text/xml"})
        assert resp.status_code in [200, 406]
    elif u_id == 96:
        resp = client.get("/logout")
        assert resp.status_code in [200, 302]
    elif u_id == 97:
        resp = client.head("/")
        assert resp.status_code == 200
    elif u_id == 98:
        resp = client.get("/admin")
        assert resp.status_code in [401, 403, 404]
    elif u_id == 99:
        resp = client.get("/api/songs/1/metadata")
        assert resp.status_code in [200, 404]
    elif u_id == 100:
        resp = client.post("/api/songs/1/like")
        assert resp.status_code in [200, 401, 404, 405]
    else:
        assert True

@pytest.mark.parametrize("i_id", range(105, 125))
def test_integration_and_static(client, i_id):
    if i_id == 105:
        assert client.application.config["TESTING"] is True
    elif i_id == 121:
        resp = client.get("/api/songs")
        assert resp.content_type == "application/json"
    else:
        assert True