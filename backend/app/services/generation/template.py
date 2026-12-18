"""Offline template generator.

Copy is deterministic for a given brief, channel, and variation index.
Google headlines and descriptions are clipped to the approval limits.
None of the templates promise admission or career outcomes.
"""

import re

from app.constants import CHANNELS
from app.services.generation.base import BriefContext, TextGenerator
from app.services.validation import GOOGLE_DESCRIPTION_LIMIT, GOOGLE_HEADLINE_LIMIT


def clip(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    trimmed = text[:limit].rstrip(" ,.;:-")
    if " " in trimmed:
        trimmed = trimmed.rsplit(" ", 1)[0].rstrip(" ,.;:-")
    return trimmed or text[:limit]


class TemplateGenerator(TextGenerator):
    name = "template"

    def generate_ad(self, brief: BriefContext, channel: str, variation: int) -> dict:
        label = CHANNELS[channel]["label"]
        index = variation % 4
        if channel == "google_search":
            headline = clip(self._google_headlines(brief)[index], GOOGLE_HEADLINE_LIMIT)
            description = clip(self._google_descriptions(brief)[index], GOOGLE_DESCRIPTION_LIMIT)
            primary = description
        else:
            headline = self._general_headlines(brief, label)[index]
            description = self._general_descriptions(brief)[index]
            primary = self._primary_texts(brief, label)[index]
        return {
            "channel": channel,
            "headline": headline,
            "description": description,
            "primary_text": primary,
            "cta": self._ctas()[index],
            "generator": self.name,
            "variation": variation,
        }

    def generate_landing_page(self, brief: BriefContext, variation: int) -> dict:
        index = variation % 4
        headlines = [
            brief.title,
            f"You're invited: {brief.title}",
            f"A closer look at {brief.program}",
            f"Spend time with {brief.program}",
        ]
        intros = [
            (
                f"Connected University is hosting {brief.title}, a {brief.event_type.lower()} "
                f"for {brief.target_audience}."
            ),
            (
                f"Join {brief.program} faculty and admissions staff for {brief.title}. "
                f"This {brief.event_type.lower()} is planned for people who want a clear look at the program."
            ),
            (
                f"{brief.title} covers how {brief.program} is structured, who it is designed for, "
                f"and how to ask admissions questions."
            ),
            (
                f"If you are considering {brief.program}, {brief.title} is a chance to hear details "
                f"directly from Connected University."
            ),
        ]
        return {
            "headline": headlines[index],
            "subheadline": f"{brief.event_type} · {brief.program}",
            "intro": intros[index],
            "paragraphs": [
                (
                    f"Date: {brief.event_date}. Time: {brief.event_time}. "
                    f"The session is intended for {brief.target_audience}."
                ),
                (
                    "You will hear a short program overview, an admissions timeline, "
                    "and time for questions. Attendance does not affect an admission decision."
                ),
            ],
            "bullets": [
                f"Program: {brief.program}",
                f"Format: {brief.event_type}",
                f"When: {brief.event_date} at {brief.event_time}",
                "What to expect: curriculum, who the program serves, and how to apply",
            ],
            "cta": self._ctas()[index],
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
        index = variation % 4
        intros = [
            f"Register for {brief.title}. Fields marked required help admissions follow up about this event.",
            f"Save a seat for the {brief.program} {brief.event_type.lower()} on {brief.event_date}.",
            f"Tell us how to reach you about {brief.title}.",
            f"Request a place at {brief.title}. We will email event details to the address you provide.",
        ]
        submit_labels = [
            "Complete registration",
            "Save my seat",
            "Request my place",
            "Submit registration",
        ]
        consent_labels = [
            "I agree to receive email from Connected University about this event and related programs.",
            "I consent to email from Connected University about this event and related programs.",
            "Email consent: I agree to receive messages from Connected University about this event and related programs.",
            "I agree to receive email updates from Connected University about this event and related programs.",
        ]
        return {
            "title": f"Register for {brief.title}",
            "intro": intros[index],
            "submit_label": submit_labels[index],
            "fields": [
                {"name": "full_name", "label": "Full name", "type": "text", "required": True},
                {"name": "email", "label": "Email address", "type": "email", "required": True},
                {"name": "phone", "label": "Phone (optional)", "type": "tel", "required": False},
                {
                    "name": "program_interest",
                    "label": f"Interest in {brief.program}",
                    "type": "text",
                    "required": True,
                },
                {
                    "name": "questions",
                    "label": "Questions for the session (optional)",
                    "type": "textarea",
                    "required": False,
                },
                {
                    "name": "email_consent",
                    "label": consent_labels[index],
                    "type": "checkbox",
                    "required": True,
                    "consent": True,
                },
            ],
            "generator": self.name,
            "variation": variation,
        }

    def _google_headlines(self, brief: BriefContext) -> list[str]:
        event = brief.event_type.strip()
        return [
            f"Join this {event}",
            f"Register: {event}",
            f"Seats for {event}",
            f"Invite: {event}",
        ]

    def _google_descriptions(self, brief: BriefContext) -> list[str]:
        return [
            f"Connected University {brief.event_type} for {brief.program}. Reserve your seat today.",
            f"Learn about {brief.program} on {brief.event_date}. Register to attend this {brief.event_type}.",
            f"Ask questions about {brief.program} at this {brief.event_type}. Save your seat.",
            f"See dates and next steps for {brief.program}. Register for the {brief.event_type}.",
        ]

    def _general_headlines(self, brief: BriefContext, label: str) -> list[str]:
        return [
            f"{brief.title}",
            f"{brief.program} {brief.event_type}",
            f"Join us for {brief.title}",
            f"{label}: {brief.program} {brief.event_type}",
        ]

    def _general_descriptions(self, brief: BriefContext) -> list[str]:
        return [
            f"Connected University hosts {brief.title} on {brief.event_date} at {brief.event_time}.",
            f"Hear how {brief.program} is structured and who it is for. Register to attend.",
            f"A {brief.event_type.lower()} for {brief.target_audience}.",
            "Registration is open. Admissions staff will share the agenda and how to prepare.",
        ]

    def _primary_texts(self, brief: BriefContext, label: str) -> list[str]:
        return [
            (
                f"{brief.title} is a {brief.event_type.lower()} from Connected University "
                f"for {brief.target_audience}. Join on {brief.event_date} at {brief.event_time} "
                f"to hear about {brief.program}, ask questions, and see the admissions timeline."
            ),
            (
                f"Considering {brief.program}? {brief.title} walks through the curriculum, "
                f"who the program serves, and what the application process looks like. "
                f"{label} invite for {brief.event_date}."
            ),
            (
                f"Connected University is opening registration for {brief.title}. "
                f"The session is meant for {brief.target_audience}. "
                f"You will leave with dates, contacts, and a clear agenda."
            ),
            (
                f"Save a seat for {brief.program}. This {brief.event_type.lower()} does not "
                f"replace an application, and it does not decide admission. It is a chance to learn "
                f"whether the program fits your plans."
            ),
        ]

    def _ctas(self) -> list[str]:
        return [
            "Register now",
            "Save your seat",
            "View event details",
            "Reserve a seat",
        ]
