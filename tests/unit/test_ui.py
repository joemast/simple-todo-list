def test_root_page_includes_accessible_todo_controls_and_feedback_states(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'<form id="todo-form">' in response.data
    assert b'<label for="new-todo">Add a task</label>' in response.data
    assert b'id="feedback"' in response.data
    assert b'role="alert"' in response.data
    assert b'id="empty-state"' in response.data
    assert b'id="todo-list"' in response.data


def test_root_page_references_its_static_assets(client):
    response = client.get("/")

    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/app.css").status_code == 200
    assert b"/static/app.js" in response.data
    assert b"/static/app.css" in response.data