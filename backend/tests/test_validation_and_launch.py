from tests.helpers import auth, draft_campaign, login


def _asset(campaign, **query):
    for asset in campaign["assets"]:
        if all(asset.get(key) == value for key, value in query.items()):
            return asset
    raise AssertionError(f"No asset matched {query}")


def _save(client, token, asset, **changes):
    content = dict(asset["content"])
    content.update(changes)
    response = client.put(
        f"/api/assets/{asset['id']}",
        json={"content": content},
        headers=auth(token),
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_google_headline_limit_blocks_approval(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    asset = _asset(campaign, channel="google_search")
    saved = _save(client, token, asset, headline="H" * 31, description="Register for this Connected University webinar.")
    assert saved["status"] == "draft"
    approved = client.post(f"/api/assets/{asset['id']}/approve", headers=auth(token))
    assert approved.status_code == 400
    errors = " ".join(approved.json()["detail"]["errors"])
    assert "30" in errors


def test_google_description_limit_blocks_approval(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    asset = _asset(campaign, channel="google_search")
    _save(client, token, asset, headline="Join this Webinar", description="D" * 91)
    approved = client.post(f"/api/assets/{asset['id']}/approve", headers=auth(token))
    assert approved.status_code == 400
    errors = " ".join(approved.json()["detail"]["errors"])
    assert "90" in errors


def test_guaranteed_admission_promise_blocks_approval(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    asset = _asset(campaign, channel="meta")
    _save(
        client,
        token,
        asset,
        primary_text="Join us for guaranteed admission to the Online MBA and a guaranteed career.",
    )
    approved = client.post(f"/api/assets/{asset['id']}/approve", headers=auth(token))
    assert approved.status_code == 400
    errors = " ".join(approved.json()["detail"]["errors"]).lower()
    assert "guaranteed" in errors


def test_missing_email_consent_blocks_approval(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    asset = _asset(campaign, kind="registration_form")
    fields = [field for field in asset["content"]["fields"] if field["name"] != "email_consent"]
    assert fields
    _save(client, token, asset, fields=fields)
    approved = client.post(f"/api/assets/{asset['id']}/approve", headers=auth(token))
    assert approved.status_code == 400
    errors = " ".join(approved.json()["detail"]["errors"]).lower()
    assert "email-consent" in errors


def test_launch_is_blocked_until_every_asset_is_approved(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    headers = auth(token)
    blocked = client.post(
        f"/api/campaigns/{campaign['id']}/launch",
        json={"confirmed": True},
        headers=headers,
    )
    assert blocked.status_code == 400
    assert "approved" in blocked.json()["detail"]["message"].lower()


def test_launch_succeeds_when_all_assets_are_approved(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    headers = auth(token)
    for asset in campaign["assets"]:
        approved = client.post(f"/api/assets/{asset['id']}/approve", headers=headers)
        assert approved.status_code == 200, approved.text
        assert approved.json()["validation_errors"] == []
    unconfirmed = client.post(
        f"/api/campaigns/{campaign['id']}/launch",
        json={"confirmed": False},
        headers=headers,
    )
    assert unconfirmed.status_code == 400
    launched = client.post(
        f"/api/campaigns/{campaign['id']}/launch",
        json={"confirmed": True},
        headers=headers,
    )
    assert launched.status_code == 200, launched.text
    body = launched.json()
    assert body["status"] == "launched"
    assert len(body["launch_summary"]["items"]) == len(campaign["assets"])
    assert "Simulated launch" in body["launch_summary"]["note"]


def test_edit_approval_and_launch_are_written_to_the_audit_log(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    headers = auth(token)
    landing = _asset(campaign, kind="landing_page")
    saved = _save(client, token, landing, headline="Updated webinar headline")
    assert saved["content"]["headline"] == "Updated webinar headline"

    reloaded = client.get(f"/api/campaigns/{campaign['id']}", headers=headers)
    for asset in reloaded.json()["assets"]:
        approved = client.post(f"/api/assets/{asset['id']}/approve", headers=headers)
        assert approved.status_code == 200, approved.text
    launched = client.post(
        f"/api/campaigns/{campaign['id']}/launch",
        json={"confirmed": True},
        headers=headers,
    )
    assert launched.status_code == 200, launched.text

    logs = client.get("/api/audit-logs", headers=headers)
    assert logs.status_code == 200
    rows = [row for row in logs.json() if row["campaign_id"] == campaign["id"]]
    actions = [row["action"] for row in rows]
    assert "edit" in actions
    assert "approve" in actions
    assert "launch" in actions
    edit = next(row for row in rows if row["action"] == "edit")
    assert edit["user_email"] == "marketing@example.edu"
    assert edit["created_at"]
    assert edit["details"]["asset_id"] == landing["id"]
    launch = next(row for row in rows if row["action"] == "launch")
    assert launch["details"]["simulated"] is True


def test_regenerate_uses_a_different_template_and_is_audited_as_an_edit(client):
    token, _user = login(client)
    campaign = draft_campaign(client, token)
    asset = _asset(campaign, channel="google_search")
    original = asset["content"]["headline"]
    regenerated = client.post(f"/api/assets/{asset['id']}/regenerate", headers=auth(token))
    assert regenerated.status_code == 200, regenerated.text
    body = regenerated.json()
    assert body["variation"] == asset["variation"] + 1
    assert body["content"]["headline"] != original
    assert body["status"] == "draft"
    assert len(body["content"]["headline"]) <= 30
    assert len(body["content"]["description"]) <= 90
    logs = client.get("/api/audit-logs", headers=auth(token)).json()
    match = [
        row
        for row in logs
        if row["action"] == "edit" and row["details"].get("type") == "regenerate" and row["details"].get("asset_id") == asset["id"]
    ]
    assert match
