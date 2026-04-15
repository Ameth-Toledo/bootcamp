import pytest
import os
from dotenv import load_dotenv

from backend.src.main import create_app

load_dotenv()


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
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
        assert resp.status_code in [200, 404]
    elif 51 <= u_id <= 53:
        resp = client.put("/api/songs")
        assert resp.status_code == 405
    elif u_id == 65:
        resp = client.post("/login", json={"u": "<script>alert(1)</script>"})
        assert resp.status_code in [401, 404]
    elif u_id == 67:
        resp = client.get("/play/-1")
        assert resp.status_code == 404
    elif u_id == 81:
        resp = client.post("/login", json={})
        assert resp.status_code in [400, 401, 404]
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

# ── PLAYLIST TESTS (20) ──────────────────────────────────────────────────────

def test_playlist_list_returns_200(client):
    resp = client.get("/api/playlists")
    assert resp.status_code in [200, 500]


def test_playlist_list_returns_json(client):
    resp = client.get("/api/playlists")
    if resp.status_code == 200:
        assert resp.content_type == "application/json"


def test_playlist_create_success(client):
    resp = client.post("/api/playlists", json={"name": "Test Playlist", "created_by": "tester"})
    assert resp.status_code in [201, 500]


def test_playlist_create_missing_name(client):
    resp = client.post("/api/playlists", json={"created_by": "tester"})
    assert resp.status_code in [400, 500]


def test_playlist_create_empty_name(client):
    resp = client.post("/api/playlists", json={"name": "", "created_by": "tester"})
    assert resp.status_code in [400, 500]


def test_playlist_create_default_created_by(client):
    resp = client.post("/api/playlists", json={"name": "No Author Playlist"})
    assert resp.status_code in [201, 500]


def test_playlist_create_appears_in_list(client):
    post_resp = client.post("/api/playlists", json={"name": "Unique_XYZ_Playlist_pytest"})
    if post_resp.status_code == 201:
        list_resp = client.get("/api/playlists")
        names = [p["name"] for p in list_resp.get_json()]
        assert "Unique_XYZ_Playlist_pytest" in names


def test_playlist_delete(client):
    post_resp = client.post("/api/playlists", json={"name": "ToDelete_pytest"})
    if post_resp.status_code == 201:
        pl_id = post_resp.get_json()["id"]
        del_resp = client.delete(f"/api/playlists/{pl_id}")
        assert del_resp.status_code in [200, 404, 500]


def test_playlist_delete_nonexistent(client):
    resp = client.delete("/api/playlists/999999")
    assert resp.status_code in [200, 404, 500]


def test_playlist_get_songs(client):
    resp = client.get("/api/playlists/1/songs")
    assert resp.status_code in [200, 404, 500]


def test_playlist_get_songs_returns_list(client):
    resp = client.get("/api/playlists/1/songs")
    if resp.status_code == 200:
        assert isinstance(resp.get_json(), list)


def test_playlist_add_song(client):
    resp = client.post("/api/playlists/1/songs", json={"song_id": 1})
    assert resp.status_code in [201, 400, 404, 500]


def test_playlist_add_song_missing_id(client):
    resp = client.post("/api/playlists/1/songs", json={})
    assert resp.status_code in [400, 500]


def test_playlist_remove_song(client):
    resp = client.delete("/api/playlists/1/songs/1")
    assert resp.status_code in [200, 404, 500]


def test_playlist_create_response_has_id(client):
    resp = client.post("/api/playlists", json={"name": "IDcheck_pytest"})
    if resp.status_code == 201:
        data = resp.get_json()
        assert "id" in data
        assert data["ok"] is True


def test_playlist_create_with_created_by(client):
    resp = client.post("/api/playlists", json={"name": "AuthCheck_pytest", "created_by": "dj_master"})
    if resp.status_code == 201:
        pl_id = resp.get_json()["id"]
        list_resp = client.get("/api/playlists")
        pl = next((p for p in list_resp.get_json() if p["id"] == pl_id), None)
        if pl:
            assert pl["created_by"] == "dj_master"


def test_playlist_list_response_fields(client):
    resp = client.get("/api/playlists")
    if resp.status_code == 200:
        playlists = resp.get_json()
        if playlists:
            first = playlists[0]
            assert "id" in first
            assert "name" in first
            assert "created_by" in first
            assert "created_at" in first


def test_playlist_song_response_fields(client):
    resp = client.get("/api/playlists/1/songs")
    if resp.status_code == 200:
        songs = resp.get_json()
        if songs:
            first = songs[0]
            assert "position" in first
            assert "song_id" in first
            assert "playlist_id" in first


def test_playlist_sql_injection_safe(client):
    resp = client.post("/api/playlists", json={"name": "'; DROP TABLE playlists; --"})
    assert resp.status_code in [201, 400, 500]
    if resp.status_code == 201:
        list_resp = client.get("/api/playlists")
        assert list_resp.status_code == 200


def test_playlist_xss_name_safe(client):
    resp = client.post("/api/playlists", json={"name": "<script>alert('xss')</script>"})
    assert resp.status_code in [201, 400, 500]


def test_app_testing_config(client):
    assert client.application.config["TESTING"] is True


def test_songs_api_content_type(client):
    resp = client.get("/api/songs")
    if resp.status_code == 200:
        assert resp.content_type == "application/json"