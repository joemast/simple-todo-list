def create_todo(client, title="Buy milk"):
    response = client.post("/api/todos", json={"title": title})

    assert response.status_code == 201
    return response.get_json()["todo"]


def test_owner_can_create_list_update_complete_reopen_and_delete_a_todo(client):
    todo = create_todo(client)
    assert todo == {"id": 1, "title": "Buy milk", "completed": False}

    assert client.get("/api/todos").get_json() == {"todos": [todo]}

    response = client.patch(f"/api/todos/{todo['id']}", json={"title": "Buy oat milk"})
    assert response.get_json()["todo"]["title"] == "Buy oat milk"

    response = client.patch(f"/api/todos/{todo['id']}", json={"completed": True})
    assert response.get_json()["todo"]["completed"] is True

    response = client.patch(f"/api/todos/{todo['id']}", json={"completed": False})
    assert response.get_json()["todo"]["completed"] is False

    assert client.delete(f"/api/todos/{todo['id']}").status_code == 204
    assert client.get("/api/todos").get_json() == {"todos": []}


def test_api_rejects_invalid_titles_and_does_not_create_todos(client):
    for payload in ({}, {"title": "   "}, {"title": "a" * 201}):
        response = client.post("/api/todos", json=payload)
        assert response.status_code == 400
        assert "error" in response.get_json()

    assert client.get("/api/todos").get_json() == {"todos": []}


def test_api_rejects_invalid_updates_and_returns_json_for_unknown_todos(client):
    todo = create_todo(client)

    for payload in ({}, {"title": " "}, {"completed": "yes"}):
        response = client.patch(f"/api/todos/{todo['id']}", json=payload)
        assert response.status_code == 400
        assert "error" in response.get_json()

    response = client.patch("/api/todos/999", json={"completed": True})
    assert response.status_code == 404
    assert "error" in response.get_json()

    response = client.delete("/api/todos/999")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_other_session_cannot_access_or_mutate_a_todo(app, client):
    todo = create_todo(client)
    other_client = app.test_client()

    assert other_client.get("/api/todos").get_json() == {"todos": []}
    assert other_client.patch(f"/api/todos/{todo['id']}", json={"title": "Stolen"}).status_code == 404
    assert other_client.delete(f"/api/todos/{todo['id']}").status_code == 404
    assert client.get("/api/todos").get_json()["todos"] == [todo]


def test_same_cookie_session_persists_todos_in_a_new_client(app, client):
    todo = create_todo(client)
    session_cookie = client.get_cookie("session")
    new_client = app.test_client()
    new_client.set_cookie("session", session_cookie.value)

    assert new_client.get("/api/todos").get_json() == {"todos": [todo]}


def test_clearing_cookie_starts_an_empty_todo_list(client):
    todo = create_todo(client)
    client.delete_cookie("session")

    assert client.get("/api/todos").get_json() == {"todos": []}
    assert client.patch(f"/api/todos/{todo['id']}", json={"completed": True}).status_code == 404