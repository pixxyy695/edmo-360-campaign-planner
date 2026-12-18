import json

from app.constants import CHANNELS
from app.models import Asset, Campaign, Recommendation
from app.schemas import AssetOut, CampaignOut, CampaignSummary, RecommendationOut
from app.services.recommendations import assumption_note, selected_totals
from app.services.validation import validate_asset


def channel_label(channel: str | None) -> str | None:
    if channel is None:
        return None
    spec = CHANNELS.get(channel)
    return spec["label"] if spec else channel


def recommendation_out(row: Recommendation) -> RecommendationOut:
    return RecommendationOut(
        id=row.id,
        channel=row.channel,
        channel_label=channel_label(row.channel) or row.channel,
        audience=row.audience,
        reason=row.reason,
        budget=row.budget,
        cost_per_registration=row.cost_per_registration,
        estimated_registrations=row.estimated_registrations,
        selected=row.selected,
        is_paid=row.is_paid,
    )


def load_content(asset: Asset) -> dict:
    try:
        parsed = json.loads(asset.content or "{}")
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def asset_out(asset: Asset) -> AssetOut:
    content = load_content(asset)
    return AssetOut(
        id=asset.id,
        kind=asset.kind,
        channel=asset.channel,
        channel_label=channel_label(asset.channel),
        title=asset.title,
        content=content,
        status=asset.status,
        variation=asset.variation,
        validation_errors=validate_asset(asset, content),
        updated_at=asset.updated_at,
    )


def campaign_out(campaign: Campaign) -> CampaignOut:
    paid, owned, registrations = selected_totals(campaign.recommendations)
    summary = None
    if campaign.launch_summary:
        try:
            summary = json.loads(campaign.launch_summary)
        except json.JSONDecodeError:
            summary = None
    return CampaignOut(
        id=campaign.id,
        event_type=campaign.event_type,
        program=campaign.program,
        title=campaign.title,
        event_date=campaign.event_date,
        event_time=campaign.event_time,
        target_audience=campaign.target_audience,
        registration_goal=campaign.registration_goal,
        paid_budget=campaign.paid_budget,
        status=campaign.status,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
        launched_at=campaign.launched_at,
        launch_summary=summary,
        recommendations=[recommendation_out(row) for row in campaign.recommendations],
        assets=[asset_out(asset) for asset in campaign.assets],
        selected_paid_budget=paid,
        selected_owned_budget=owned,
        estimated_registrations=registrations,
        assumption_note=assumption_note(),
    )


def campaign_summary(campaign: Campaign) -> CampaignSummary:
    _, _, registrations = selected_totals(campaign.recommendations)
    return CampaignSummary(
        id=campaign.id,
        title=campaign.title,
        program=campaign.program,
        event_type=campaign.event_type,
        event_date=campaign.event_date,
        status=campaign.status,
        registration_goal=campaign.registration_goal,
        paid_budget=campaign.paid_budget,
        estimated_registrations=registrations,
        updated_at=campaign.updated_at,
    )
