def _signup_and_login(client):
    client.post(
        "/auth/signup",
        json={"name": "Teacher", "email": "teacher@example.com", "password": "secret123"},
    )
    res = client.post(
        "/auth/token", data={"username": "teacher@example.com", "password": "secret123"}
    )
    return res.json()["access_token"]


def _setup_class_and_student(client, token):
    headers = {"Authorization": f"Bearer {token}"}
    class_res = client.post("/classes", json={"name": "Grade 5"}, headers=headers)
    class_id = class_res.json()["id"]
    client.post(
        "/students",
        json={"name": "Ali", "phone_number": "+10000000001", "class_group_id": class_id},
        headers=headers,
    )
    return class_id


def test_attendance_webhook(client):
    token = _signup_and_login(client)
    _setup_class_and_student(client, token)

    res = client.post(
        "/webhook/twilio",
        data={"From": "whatsapp:+10000000001", "Body": "present"},
    )
    assert res.status_code == 200
    assert "Attendance recorded" in res.text


def test_quiz_webhook_scoring(client):
    token = _signup_and_login(client)
    class_id = _setup_class_and_student(client, token)
    headers = {"Authorization": f"Bearer {token}"}
    client.post(
        "/quizzes",
        json={
            "title": "Math Quiz 1",
            "class_group_id": class_id,
            "keyword": "QUIZ1",
            "correct_answers": "A,B,C",
            "topic": "fractions",
        },
        headers=headers,
    )

    res = client.post(
        "/webhook/twilio",
        data={"From": "whatsapp:+10000000001", "Body": "QUIZ1 A B C"},
    )
    assert res.status_code == 200
    assert "100.0%" in res.text


def test_unknown_number(client):
    res = client.post(
        "/webhook/twilio",
        data={"From": "whatsapp:+19999999999", "Body": "present"},
    )
    assert res.status_code == 200
    assert "isn't registered" in res.text
