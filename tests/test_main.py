def test_list_notes_empty(client):
    resp = client.get("/notes")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_note(client):
    resp = client.post("/notes", json={"title": "First note", "content": "Hello world"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "First note"
    assert data["content"] == "Hello world"
    assert "id" in data
    assert "created_at" in data


def test_get_note(client):
    created = client.post("/notes", json={"title": "Get me", "content": "Some content"}).json()
    resp = client.get(f"/notes/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Get me"


def test_get_note_not_found(client):
    resp = client.get("/notes/99999")
    assert resp.status_code == 404


def test_update_note_title_only(client):
    created = client.post("/notes", json={"title": "Old title", "content": "Keep this"}).json()
    resp = client.put(f"/notes/{created['id']}", json={"title": "New title"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "New title"
    assert data["content"] == "Keep this"  # content unchanged


def test_update_note_not_found(client):
    resp = client.put("/notes/99999", json={"title": "Ghost"})
    assert resp.status_code == 404


def test_delete_note(client):
    created = client.post("/notes", json={"title": "Delete me", "content": "bye"}).json()
    resp = client.delete(f"/notes/{created['id']}")
    assert resp.status_code == 204
    # confirm it's gone
    assert client.get(f"/notes/{created['id']}").status_code == 404


def test_delete_note_not_found(client):
    resp = client.delete("/notes/99999")
    assert resp.status_code == 404


def test_list_notes_shows_all(client):
    client.post("/notes", json={"title": "A", "content": "1"})
    client.post("/notes", json={"title": "B", "content": "2"})
    resp = client.get("/notes")
    assert resp.status_code == 200
    assert len(resp.json()) == 2
