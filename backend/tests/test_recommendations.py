from tests.helpers import auth, create_campaign, login


def test_negative_budget_and_goal_are_rejected(client):
    token, _user = login(client)
    negative_budget = create_campaign(client, token, paid_budget=-25)
    assert negative_budget.status_code == 422

    negative_goal = create_campaign(client, token, registration_goal=-1)
    assert negative_goal.status_code == 422

    created = create_campaign(client, token)
    assert created.status_code == 201, created.text
    campaign_id = created.json()["id"]
    headers = auth(token)
    recommended = client.post(f"/api/campaigns/{campaign_id}/recommendations", headers=headers)
    assert recommended.status_code == 200, recommended.text
    body = recommended.json()
    recommendations = body["recommendations"]
    assert 4 <= len(recommendations) <= 6

    payload = {
        "recommendations": [
            {
                "id": item["id"],
                "budget": -5 if index == 0 else item["budget"],
                "selected": item["selected"],
            }
            for index, item in enumerate(recommendations)
        ]
    }
    updated = client.put(
        f"/api/campaigns/{campaign_id}/recommendations",
        json=payload,
        headers=headers,
    )
    assert updated.status_code == 422


def test_budget_edit_updates_estimated_registrations_and_paid_cap(client):
    token, _user = login(client)
    created = create_campaign(client, token, paid_budget=1000, registration_goal=40)
    campaign_id = created.json()["id"]
    headers = auth(token)
    recommended = client.post(f"/api/campaigns/{campaign_id}/recommendations", headers=headers)
    body = recommended.json()
    recommendations = body["recommendations"]
    paid = [item for item in recommendations if item["is_paid"]]
    assert paid
    target = paid[0]
    cost = target["cost_per_registration"]
    new_budget = cost
    remainder = round(body["paid_budget"] - new_budget, 2)
    others = [item for item in paid if item["id"] != target["id"]]
    payload = []
    for item in recommendations:
        budget = item["budget"]
        if item["id"] == target["id"]:
            budget = new_budget
        elif others and item["id"] == others[0]["id"]:
            budget = remainder
        elif item["is_paid"]:
            budget = 0
        payload.append({"id": item["id"], "budget": budget, "selected": True})

    saved = client.put(
        f"/api/campaigns/{campaign_id}/recommendations",
        json={"recommendations": payload},
        headers=headers,
    )
    assert saved.status_code == 200, saved.text
    saved_target = next(item for item in saved.json()["recommendations"] if item["id"] == target["id"])
    assert saved_target["estimated_registrations"] == int(new_budget // cost)
    assert saved.json()["selected_paid_budget"] == 1000

    over = []
    for item in saved.json()["recommendations"]:
        if item["id"] == target["id"]:
            budget = 1500
            selected = True
        elif item["is_paid"]:
            budget = 0
            selected = True
        else:
            budget = item["budget"]
            selected = item["selected"]
        over.append({"id": item["id"], "budget": budget, "selected": selected})
    rejected = client.put(
        f"/api/campaigns/{campaign_id}/recommendations",
        json={"recommendations": over},
        headers=headers,
    )
    assert rejected.status_code == 400
    assert "exceeds" in rejected.json()["detail"]
