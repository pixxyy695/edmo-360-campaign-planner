from tests.helpers import BRIEF, auth, login


def test_marketing_login_succeeds(client):
    token, user = login(client)
    assert token
    assert user["email"] == "marketing@example.edu"
    assert user["role"] == "marketing"
    assert "password" not in user
    me = client.get("/api/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["role"] == "marketing"


def test_invalid_login_is_rejected(client):
    wrong_password = client.post(
        "/api/auth/login",
        json={"email": "marketing@example.edu", "password": "not-the-password"},
    )
    unknown = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.edu", "password": "Marketing123!"},
    )
    assert wrong_password.status_code == 401
    assert unknown.status_code == 401
    assert wrong_password.json()["detail"] == "Invalid email or password."


def test_admissions_advisor_cannot_use_planner_api(client):
    token, user = login(client, "advisor@example.edu", "Advisor123!")
    assert user["role"] == "advisor"
    headers = auth(token)
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.get("/api/campaigns", headers=headers).status_code == 403
    created = client.post("/api/campaigns", json=BRIEF, headers=headers)
    assert created.status_code == 403
    assert client.get("/api/audit-logs", headers=headers).status_code == 403
    launch = client.post("/api/campaigns/1/launch", json={"confirmed": True}, headers=headers)
    assert launch.status_code == 403
    assert "cannot use the campaign planner" in launch.json()["detail"]
