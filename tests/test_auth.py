def test_signup_and_login(client):
    signup_res = client.post(
        "/auth/signup",
        json={"name": "Jane Doe", "email": "jane@example.com", "password": "secret123"},
    )
    assert signup_res.status_code == 201
    assert signup_res.json()["email"] == "jane@example.com"

    login_res = client.post(
        "/auth/token",
        data={"username": "jane@example.com", "password": "secret123"},
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_login_wrong_password(client):
    client.post(
        "/auth/signup",
        json={"name": "Jane Doe", "email": "jane2@example.com", "password": "secret123"},
    )
    res = client.post(
        "/auth/token",
        data={"username": "jane2@example.com", "password": "wrongpass"},
    )
    assert res.status_code == 401
