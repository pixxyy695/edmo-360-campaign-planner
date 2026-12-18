"""Build 4–6 channel recommendations from an event brief."""

from app.constants import ASSUMPTION_NOTE, CHANNELS
from app.models import Campaign, Recommendation


def estimate_registrations(budget: float, cost_per_registration: float) -> int:
    if budget < 0:
        raise ValueError("Budget cannot be negative")
    if cost_per_registration <= 0 or budget == 0:
        return 0
    return int(budget // cost_per_registration)


def allocate_paid_budgets(total: float, channels: list[str]) -> dict[str, float]:
    paid = [channel for channel in channels if CHANNELS[channel]["paid"]]
    weights = [CHANNELS[channel]["weight"] for channel in paid]
    cents = int(round(total * 100))
    weight_sum = sum(weights)
    if cents < 0:
        raise ValueError("Budget cannot be negative")
    if not paid or weight_sum == 0 or cents == 0:
        return {channel: 0.0 for channel in paid}
    raw = [cents * weight // weight_sum for weight in weights]
    remainder = cents - sum(raw)
    order = sorted(range(len(paid)), key=lambda index: weights[index], reverse=True)
    for offset in range(remainder):
        raw[order[offset % len(raw)]] += 1
    return {channel: raw[index] / 100 for index, channel in enumerate(paid)}


def choose_channels(campaign: Campaign) -> list[str]:
    """Always return between 4 and 6 channels.

    Meta, Google Search, organic, and email are the base.
    LinkedIn is added for professional or graduate audiences, or larger budgets.
    Retargeting is added when the paid budget can support an extra channel.
    """
    channels = ["meta", "google_search", "organic", "email"]
    text = f"{campaign.target_audience} {campaign.program} {campaign.event_type}".lower()
    professional_markers = (
        "professional",
        "alumni",
        "mba",
        "graduate",
        "master",
        "employer",
        "working",
        "career",
    )
    professional = any(marker in text for marker in professional_markers)
    if professional or campaign.paid_budget >= 3000:
        channels.insert(1, "linkedin")
    if campaign.paid_budget >= 1000:
        channels.append("retargeting")
    # Stable order, capped at 6. The base set already guarantees 4.
    ordered = [channel for channel in ("meta", "linkedin", "google_search", "retargeting", "organic", "email") if channel in channels]
    return ordered[:6]


def audience_for(channel: str, campaign: Campaign) -> str:
    audience = campaign.target_audience.strip()
    if channel == "meta":
        return f"{audience}, reached through interest and lookalike audiences"
    if channel == "linkedin":
        return f"{audience}, with emphasis on professionals considering {campaign.program}"
    if channel == "google_search":
        return f"People searching for {campaign.program} and {campaign.event_type.lower()} events"
    if channel == "retargeting":
        return f"Recent Connected University visitors who overlap with {audience}"
    if channel == "organic":
        return f"Followers and community members interested in {campaign.program}"
    return f"Opted-in contacts who match {audience}"


def reason_for(channel: str, campaign: Campaign) -> str:
    reasons = {
        "meta": (
            f"Social reach is a practical way to tell {campaign.target_audience} about "
            f"{campaign.title} before the event date."
        ),
        "linkedin": (
            f"LinkedIn fits {campaign.program} when the audience includes professionals "
            f"comparing graduate or career-oriented programs."
        ),
        "google_search": (
            f"Search captures people already looking for {campaign.program} or a "
            f"{campaign.event_type.lower()}."
        ),
        "retargeting": (
            "Retargeting reminds people who already viewed Connected University content "
            "to finish registering."
        ),
        "organic": (
            f"Owned posts can explain {campaign.title} without drawing on the paid advertising budget."
        ),
        "email": (
            f"Email reaches people you already have permission to contact about {campaign.program}."
        ),
    }
    return reasons[channel]


def build_recommendations(campaign: Campaign) -> list[Recommendation]:
    channels = choose_channels(campaign)
    if not 4 <= len(channels) <= 6:
        raise RuntimeError("Recommendation engine must return 4 to 6 channels")
    paid_budgets = allocate_paid_budgets(campaign.paid_budget, channels)
    rows: list[Recommendation] = []
    for index, channel in enumerate(channels):
        spec = CHANNELS[channel]
        if spec["paid"]:
            budget = paid_budgets.get(channel, 0.0)
        else:
            budget = float(spec["default_budget"])
        cpr = float(spec["cpr"])
        rows.append(
            Recommendation(
                campaign_id=campaign.id,
                channel=channel,
                audience=audience_for(channel, campaign),
                reason=reason_for(channel, campaign),
                budget=budget,
                cost_per_registration=cpr,
                estimated_registrations=estimate_registrations(budget, cpr),
                selected=True,
                is_paid=bool(spec["paid"]),
                sort_order=index,
            )
        )
    return rows


def selected_totals(recommendations: list[Recommendation]) -> tuple[float, float, int]:
    paid = 0.0
    owned = 0.0
    registrations = 0
    for item in recommendations:
        if not item.selected:
            continue
        if item.is_paid:
            paid += item.budget
        else:
            owned += item.budget
        registrations += item.estimated_registrations
    return round(paid, 2), round(owned, 2), registrations


def assumption_note() -> str:
    return ASSUMPTION_NOTE
