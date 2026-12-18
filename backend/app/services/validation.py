"""Server-side approval checks.

Google Ads limits and misleading-promise rules apply when an asset is approved.
The registration form must contain an explicit email-consent field.
Callers must use this module from the API so a direct request cannot skip it.
"""

import re

from app.models import Asset

# Substrings checked against lowercased advertising and form copy.
PROMISE_PHRASES = (
    "guaranteed admission",
    "guarantee admission",
    "guaranteed acceptance",
    "guarantee acceptance",
    "guaranteed outcome",
    "guaranteed outcomes",
    "guarantee outcome",
    "guarantee outcomes",
    "guaranteed employment",
    "guarantee employment",
    "guaranteed job",
    "guaranteed jobs",
    "guarantee a job",
    "guaranteed career",
    "guarantee career",
    "guaranteed placement",
    "guaranteed result",
    "guaranteed results",
    "job guarantee",
    "employment guarantee",
    "admission guarantee",
    "career guarantee",
    "guaranteed to get in",
    "we guarantee admission",
    "we guarantee employment",
    "we guarantee a job",
    "we guarantee outcomes",
    "we guarantee career",
    "promise admission",
    "promises admission",
    "promised admission",
    "promise employment",
    "promise a job",
    "100% admission",
    "100% acceptance",
    "100% job",
    "100% placement",
)

PROMISE_PATTERNS = (
    re.compile(
        r"guarant\w*\s+(?:\w+\s+){0,4}(admission|acceptance|employment|job|career|outcome|placement|result)",
        re.IGNORECASE,
    ),
    re.compile(
        r"(admission|acceptance|employment|job|career|outcome|placement)\w*\s+(?:\w+\s+){0,3}guarant",
        re.IGNORECASE,
    ),
)

GOOGLE_HEADLINE_LIMIT = 30
GOOGLE_DESCRIPTION_LIMIT = 90


def collect_text(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(collect_text(item) for item in value.values())
    if isinstance(value, list):
        return " ".join(collect_text(item) for item in value)
    return ""


def has_email_consent(content: dict) -> bool:
    fields = content.get("fields") if isinstance(content, dict) else None
    if not isinstance(fields, list):
        return False
    for field in fields:
        if not isinstance(field, dict):
            continue
        name = str(field.get("name") or field.get("id") or "").lower().replace("-", "_").replace(" ", "_")
        label = str(field.get("label") or "").lower()
        field_type = str(field.get("type") or "").lower()
        if name in {"email_consent", "emailconsent", "consent_email"} and field_type in {"checkbox", "consent"}:
            return True
        if field.get("consent") is True and field_type in {"checkbox", "consent"}:
            if "email" in label or "email" in name:
                return True
        if "email" in label and ("consent" in label or "agree to receive" in label):
            return True
    return False


def _promise_error(blob: str) -> str | None:
    lowered = blob.lower()
    for phrase in PROMISE_PHRASES:
        if phrase in lowered:
            return (
                "This asset promises a guaranteed admission, outcome, or career result. "
                f"Remove language like “{phrase}” before approval."
            )
    for pattern in PROMISE_PATTERNS:
        match = pattern.search(blob)
        if match:
            return (
                "This asset promises a guaranteed admission, outcome, or career result. "
                "Remove that promise before approval."
            )
    return None


def validate_content(kind: str, channel: str | None, content: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(content, dict):
        return ["Asset content must be an object."]

    promise = _promise_error(collect_text(content))
    if promise:
        errors.append(promise)

    if kind == "ad" and channel == "google_search":
        headline = str(content.get("headline") or "")
        description = str(content.get("description") or "")
        if not headline.strip():
            errors.append("Google headline is required.")
        elif len(headline) > GOOGLE_HEADLINE_LIMIT:
            errors.append(
                f"Google headline must be {GOOGLE_HEADLINE_LIMIT} characters or fewer "
                f"(currently {len(headline)})."
            )
        if not description.strip():
            errors.append("Google description is required.")
        elif len(description) > GOOGLE_DESCRIPTION_LIMIT:
            errors.append(
                f"Google description must be {GOOGLE_DESCRIPTION_LIMIT} characters or fewer "
                f"(currently {len(description)})."
            )

    if kind == "registration_form" and not has_email_consent(content):
        errors.append(
            "The registration form must include an explicit email-consent field before it can be approved."
        )

    return errors


def validate_asset(asset: Asset, content: dict | None = None) -> list[str]:
    payload = content if content is not None else None
    if payload is None:
        import json

        payload = json.loads(asset.content or "{}")
    return validate_content(asset.kind, asset.channel, payload)
