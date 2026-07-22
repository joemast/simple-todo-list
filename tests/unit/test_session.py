from todo_app.session import SESSION_ID_KEY


def test_first_request_creates_a_persistent_opaque_session_id(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Today List" in response.data
    assert b"/static/app.js" in response.data
    with client.session_transaction() as flask_session:
        session_id = flask_session[SESSION_ID_KEY]
        assert flask_session.permanent is True

    assert isinstance(session_id, str)
    assert len(session_id) >= 32