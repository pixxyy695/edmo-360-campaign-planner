BRIEF = {
    "event_type": "Webinar",
    "program": "Online MBA",
    "title": "Online MBA Admissions Webinar",
    "event_date": "2026-01-14",
    "event_time": "18:00",
    "target_audience": "Working professionals exploring graduate business programs",
    "registration_goal": 80,
    "paid_budget": 4000,
}


def login(client, email="marketing@example.edu", password="Marketing123!"):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    body = response.json()
    return body["access_token"], body["user"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def create_campaign(client, token, **overrides):
    payload = dict(BRIEF)
    payload.update(overrides)
    response = client.post("/api/campaigns", json=payload, headers=auth(token))
    return response


def draft_campaign(client, token):
    created = create_campaign(client, token)
    assert created.status_code == 201, created.text
    campaign_id = created.json()["id"]
    headers = auth(token)
    recommendations = client.post(f"/api/campaigns/{campaign_id}/recommendations", headers=headers)
    assert recommendations.status_code == 200, recommendations.text
    approved = client.post(f"/api/campaigns/{campaign_id}/approve-plan", headers=headers)
    assert approved.status_code == 200, approved.text
    drafts = client.post(f"/api/campaigns/{campaign_id}/assets/generate", headers=headers)
    assert drafts.status_code == 200, drafts.text
    return drafts.json()
