"""Channel assumptions used by the recommendation engine.

Costs are fictional planning inputs for Connected University.
Estimated registrations = floor(budget / cost_per_registration).
They are not predicted or guaranteed results.

Paid channels count against the brief's paid advertising budget.
Organic and email are owned channels: their budgets are editable planning
amounts and are not part of that paid cap.
"""

CHANNELS = {
    "meta": {
        "label": "Meta",
        "cpr": 28.0,
        "paid": True,
        "weight": 35,
    },
    "linkedin": {
        "label": "LinkedIn",
        "cpr": 55.0,
        "paid": True,
        "weight": 25,
    },
    "google_search": {
        "label": "Google Search",
        "cpr": 40.0,
        "paid": True,
        "weight": 25,
    },
    "retargeting": {
        "label": "Retargeting",
        "cpr": 18.0,
        "paid": True,
        "weight": 15,
    },
    "organic": {
        "label": "Organic",
        "cpr": 6.0,
        "paid": False,
        "weight": 0,
        "default_budget": 180.0,
    },
    "email": {
        "label": "Email",
        "cpr": 4.0,
        "paid": False,
        "weight": 0,
        "default_budget": 120.0,
    },
}

CHANNEL_ORDER = [
    "meta",
    "linkedin",
    "google_search",
    "retargeting",
    "organic",
    "email",
]

ASSUMPTION_NOTE = (
    "Estimated registrations use a fictional cost per registration for each channel: "
    "floor(budget / cost per registration). These figures are planning assumptions, "
    "not guaranteed registrations, admissions, or career outcomes."
)
