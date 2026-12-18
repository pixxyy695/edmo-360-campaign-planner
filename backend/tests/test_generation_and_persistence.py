from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.services.generation.base import BriefContext
from app.services.generation.factory import get_generator
from app.services.generation.template import TemplateGenerator
from app.services.validation import validate_content
from tests.helpers import BRIEF, auth, login


def test_template_google_copy_and_form_consent_are_valid():
    generator = TemplateGenerator()
    brief = BriefContext(
        event_type="Information session",
        program="MS in Computer Science",
        title="MS in Computer Science Information Session",
        event_date="2026-02-02",
        event_time="17:30",
        target_audience="Prospective graduate students",
        registration_goal=50,
        paid_budget=2500,
    )
    headlines = set()
    for variation in range(4):
        ad = generator.generate_ad(brief, "google_search", variation)
        assert len(ad["headline"]) <= 30
        assert len(ad["description"]) <= 90
        assert validate_content("ad", "google_search", ad) == []
        headlines.add(ad["headline"])
        landing = generator.generate_landing_page(brief, variation)
        assert landing["event"]["title"] == brief.title
        assert validate_content("landing_page", None, landing) == []
        form = generator.generate_registration_form(brief, variation)
        assert validate_content("registration_form", None, form) == []
    assert len(headlines) > 1


def test_generator_factory_uses_template_without_a_key_and_llm_with_one():
    offline = get_generator(Settings(secret_key="test", text_provider="auto", llm_api_key=""))
    online = get_generator(Settings(secret_key="test", text_provider="auto", llm_api_key="sk-test-not-used"))
    forced = get_generator(Settings(secret_key="test", text_provider="llm", llm_api_key=""))
    assert offline.name == "template"
    assert online.name == "llm"
    assert forced.name == "template"


def test_campaign_persists_across_backend_restarts(tmp_path):
    database = (tmp_path / "persist.db").resolve().as_posix()
    settings = Settings(
        secret_key="test-secret-key",
        database_url=f"sqlite:///{database}",
        text_provider="template",
        llm_api_key="",
    )
    with TestClient(create_app(settings)) as first:
        token, _user = login(first)
        created = first.post("/api/campaigns", json=BRIEF, headers=auth(token))
        assert created.status_code == 201, created.text
        campaign_id = created.json()["id"]

    with TestClient(create_app(settings)) as second:
        token, _user = login(second)
        loaded = second.get(f"/api/campaigns/{campaign_id}", headers=auth(token))
        assert loaded.status_code == 200
        assert loaded.json()["title"] == BRIEF["title"]
        assert loaded.json()["paid_budget"] == 4000
