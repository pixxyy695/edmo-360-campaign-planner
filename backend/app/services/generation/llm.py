"""Optional OpenAI-compatible provider.

Uses the same TextGenerator methods as the template generator.
The API key is read from settings, never hardcoded. If a call fails or
returns an unusable payload, the caller falls back to templates.
"""

import json
import urllib.error
import urllib.request

from app.services.generation.base import BriefContext, TextGenerator

SYSTEM = (
    "You write marketing drafts for Connected University, a fictional institution. "
    "Return only JSON. Do not promise admission, acceptance, employment, jobs, "
    "career results, or any guaranteed outcome. Be specific to the event brief. "
    "For Google Search ads the headline must be 30 characters or fewer and the "
    "description must be 90 characters or fewer."
)


class LLMGenerator(TextGenerator):
    name = "llm"

    def __init__(self, api_key: str, model: str, base_url: str):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate_ad(self, brief: BriefContext, channel: str, variation: int) -> dict:
        payload = self._complete(
            {
                "task": "ad",
                "channel": channel,
                "variation": variation,
                "brief": brief.__dict__,
                "json_keys": ["headline", "description", "primary_text", "cta"],
            }
        )
        return {
            "channel": channel,
            "headline": str(payload.get("headline") or "").strip(),
            "description": str(payload.get("description") or "").strip(),
            "primary_text": str(payload.get("primary_text") or payload.get("description") or "").strip(),
            "cta": str(payload.get("cta") or "Register now").strip(),
            "generator": self.name,
            "variation": variation,
        }

    def generate_landing_page(self, brief: BriefContext, variation: int) -> dict:
        payload = self._complete(
            {
                "task": "landing_page",
                "variation": variation,
                "brief": brief.__dict__,
                "json_keys": ["headline", "subheadline", "intro", "paragraphs", "bullets", "cta"],
            }
        )
        paragraphs = payload.get("paragraphs") or []
        bullets = payload.get("bullets") or []
        if not isinstance(paragraphs, list) or not paragraphs:
            raise ValueError("Landing page response is missing paragraphs")
        if not isinstance(bullets, list) or not bullets:
            raise ValueError("Landing page response is missing bullets")
        return {
            "headline": str(payload.get("headline") or brief.title),
            "subheadline": str(payload.get("subheadline") or brief.program),
            "intro": str(payload.get("intro") or ""),
            "paragraphs": [str(item) for item in paragraphs],
            "bullets": [str(item) for item in bullets],
            "cta": str(payload.get("cta") or "Register now"),
            "event": {
                "title": brief.title,
                "program": brief.program,
                "event_type": brief.event_type,
                "date": brief.event_date,
                "time": brief.event_time,
                "audience": brief.target_audience,
            },
            "generator": self.name,
            "variation": variation,
        }

    def generate_registration_form(self, brief: BriefContext, variation: int) -> dict:
        payload = self._complete(
            {
                "task": "registration_form",
                "variation": variation,
                "brief": brief.__dict__,
                "required_field": {
                    "name": "email_consent",
                    "type": "checkbox",
                    "consent": True,
                    "label": "Explicit email consent for Connected University",
                },
                "json_keys": ["title", "intro", "submit_label", "fields"],
            }
        )
        fields = payload.get("fields")
        if not isinstance(fields, list) or not fields:
            raise ValueError("Registration form response is missing fields")
        return {
            "title": str(payload.get("title") or f"Register for {brief.title}"),
            "intro": str(payload.get("intro") or ""),
            "submit_label": str(payload.get("submit_label") or "Complete registration"),
            "fields": fields,
            "generator": self.name,
            "variation": variation,
        }

    def _complete(self, user_payload: dict) -> dict:
        if not self.api_key:
            raise RuntimeError("LLM_API_KEY is not configured")
        body = json.dumps(
            {
                "model": self.model,
                "temperature": 0.7,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": json.dumps(user_payload)},
                ],
            }
        ).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError("LLM provider request failed") from exc
        try:
            content = raw["choices"][0]["message"]["content"]
            parsed = json.loads(content)
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise RuntimeError("LLM provider returned an unreadable response") from exc
        if not isinstance(parsed, dict):
            raise RuntimeError("LLM provider returned a non-object response")
        return parsed
