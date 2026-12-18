import json

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.config import Settings
from app.constants import CHANNELS
from app.models import Asset, Campaign, Recommendation, User, utcnow
from app.services.audit import write_audit
from app.services.generation.base import BriefContext
from app.services.generation.factory import (
    generate_ad,
    generate_landing_page,
    generate_registration_form,
    get_generator,
)
from app.services.recommendations import (
    build_recommendations,
    estimate_registrations,
)
from app.services.serialization import load_content
from app.services.validation import validate_content

LOCKED = "This campaign has already launched and can no longer be changed."


def get_campaign(db: Session, campaign_id: int) -> Campaign:
    campaign = db.scalar(
        select(Campaign)
        .where(Campaign.id == campaign_id)
        .options(selectinload(Campaign.recommendations), selectinload(Campaign.assets))
    )
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


def get_asset(db: Session, asset_id: int) -> Asset:
    asset = db.get(Asset, asset_id)
    if asset is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset


def ensure_mutable(campaign: Campaign) -> None:
    if campaign.status == "launched":
        raise HTTPException(status_code=409, detail=LOCKED)


def brief_context(campaign: Campaign) -> BriefContext:
    return BriefContext(
        event_type=campaign.event_type,
        program=campaign.program,
        title=campaign.title,
        event_date=campaign.event_date,
        event_time=campaign.event_time,
        target_audience=campaign.target_audience,
        registration_goal=campaign.registration_goal,
        paid_budget=campaign.paid_budget,
    )


def touch(campaign: Campaign) -> None:
    campaign.updated_at = utcnow()


def reload_campaign(db: Session, campaign_id: int) -> Campaign:
    # expire_on_commit is disabled, so a campaign loaded earlier in the request
    # would keep an empty relationship after new rows are inserted.
    db.expire_all()
    return get_campaign(db, campaign_id)


def paid_cents(recommendations: list[Recommendation]) -> int:
    total = 0
    for item in recommendations:
        if item.selected and item.is_paid:
            total += int(round(item.budget * 100))
    return total


def assert_paid_budget(campaign: Campaign) -> None:
    spent = paid_cents(campaign.recommendations)
    cap = int(round(campaign.paid_budget * 100))
    if spent > cap:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Selected paid budgets total ${spent / 100:.2f}, which exceeds the "
                f"paid advertising budget of ${cap / 100:.2f}."
            ),
        )


def generate_recommendation_rows(db: Session, campaign: Campaign) -> Campaign:
    ensure_mutable(campaign)
    if campaign.status not in {"draft", "recommended"}:
        raise HTTPException(
            status_code=409,
            detail="Recommendations can only be generated before the plan is approved.",
        )
    for row in list(campaign.recommendations):
        db.delete(row)
    db.flush()
    rows = build_recommendations(campaign)
    for row in rows:
        db.add(row)
    campaign.status = "recommended"
    touch(campaign)
    db.commit()
    return reload_campaign(db, campaign.id)


def update_recommendations(db: Session, campaign: Campaign, items: list) -> Campaign:
    ensure_mutable(campaign)
    if campaign.status != "recommended":
        raise HTTPException(
            status_code=409,
            detail="Budgets can be edited while the plan is still a recommendation.",
        )
    by_id = {row.id: row for row in campaign.recommendations}
    seen = set()
    for item in items:
        row = by_id.get(item.id)
        if row is None or row.campaign_id != campaign.id:
            raise HTTPException(status_code=400, detail=f"Unknown recommendation {item.id}")
        if item.budget < 0:
            raise HTTPException(status_code=400, detail="Budgets cannot be negative.")
        row.budget = round(float(item.budget), 2)
        row.selected = bool(item.selected)
        row.estimated_registrations = estimate_registrations(row.budget, row.cost_per_registration)
        seen.add(row.id)
    if seen != set(by_id):
        raise HTTPException(status_code=400, detail="Include every recommendation when saving the plan.")
    assert_paid_budget(campaign)
    touch(campaign)
    db.commit()
    return reload_campaign(db, campaign.id)


def approve_plan(db: Session, user: User, campaign: Campaign) -> Campaign:
    ensure_mutable(campaign)
    if campaign.status != "recommended":
        raise HTTPException(status_code=409, detail="Generate recommendations before approving a plan.")
    if not campaign.recommendations:
        raise HTTPException(status_code=400, detail="There are no recommendations to approve.")
    if not any(row.selected for row in campaign.recommendations):
        raise HTTPException(status_code=400, detail="Select at least one recommendation before approving the plan.")
    assert_paid_budget(campaign)
    campaign.status = "plan_approved"
    touch(campaign)
    selected = [
        {"id": row.id, "channel": row.channel, "budget": row.budget, "estimated_registrations": row.estimated_registrations}
        for row in campaign.recommendations
        if row.selected
    ]
    write_audit(
        db,
        user,
        "approve",
        campaign.id,
        {"type": "plan", "selected": selected},
    )
    db.commit()
    return reload_campaign(db, campaign.id)


def generate_assets(db: Session, settings: Settings, campaign: Campaign) -> Campaign:
    ensure_mutable(campaign)
    if campaign.status not in {"plan_approved", "drafts_ready"}:
        raise HTTPException(status_code=409, detail="Approve the plan before generating drafts.")
    if campaign.assets:
        return campaign
    generator = get_generator(settings)
    brief = brief_context(campaign)
    selected = [row for row in campaign.recommendations if row.selected]
    for row in selected:
        content = generate_ad(generator, brief, row.channel, 0)
        db.add(
            Asset(
                campaign_id=campaign.id,
                recommendation_id=row.id,
                kind="ad",
                channel=row.channel,
                title=f"{CHANNELS[row.channel]['label']} ad",
                content=json.dumps(content),
                status="draft",
                variation=0,
            )
        )
    landing = generate_landing_page(generator, brief, 0)
    db.add(
        Asset(
            campaign_id=campaign.id,
            recommendation_id=None,
            kind="landing_page",
            channel=None,
            title=f"Landing page · {campaign.title}"[:200],
            content=json.dumps(landing),
            status="draft",
            variation=0,
        )
    )
    form = generate_registration_form(generator, brief, 0)
    db.add(
        Asset(
            campaign_id=campaign.id,
            recommendation_id=None,
            kind="registration_form",
            channel=None,
            title=f"Registration form · {campaign.title}"[:200],
            content=json.dumps(form),
            status="draft",
            variation=0,
        )
    )
    campaign.status = "drafts_ready"
    touch(campaign)
    db.commit()
    return reload_campaign(db, campaign.id)


def save_asset(db: Session, user: User, asset: Asset, content: dict) -> Asset:
    campaign = get_campaign(db, asset.campaign_id)
    ensure_mutable(campaign)
    if not isinstance(content, dict):
        raise HTTPException(status_code=400, detail="Asset content must be an object.")
    asset.content = json.dumps(content)
    asset.status = "draft"
    asset.approved_at = None
    asset.approved_by_id = None
    asset.updated_at = utcnow()
    touch(campaign)
    write_audit(
        db,
        user,
        "edit",
        campaign.id,
        {"type": "save", "asset_id": asset.id, "asset_title": asset.title, "kind": asset.kind},
    )
    db.commit()
    db.refresh(asset)
    return asset


def regenerate_asset(db: Session, settings: Settings, user: User, asset: Asset) -> Asset:
    campaign = get_campaign(db, asset.campaign_id)
    ensure_mutable(campaign)
    generator = get_generator(settings)
    brief = brief_context(campaign)
    variation = asset.variation + 1
    if asset.kind == "ad":
        if not asset.channel:
            raise HTTPException(status_code=400, detail="This ad has no channel.")
        content = generate_ad(generator, brief, asset.channel, variation)
    elif asset.kind == "landing_page":
        content = generate_landing_page(generator, brief, variation)
    elif asset.kind == "registration_form":
        content = generate_registration_form(generator, brief, variation)
    else:
        raise HTTPException(status_code=400, detail="This asset cannot be regenerated.")
    asset.content = json.dumps(content)
    asset.variation = variation
    asset.status = "draft"
    asset.approved_at = None
    asset.approved_by_id = None
    asset.updated_at = utcnow()
    touch(campaign)
    write_audit(
        db,
        user,
        "edit",
        campaign.id,
        {
            "type": "regenerate",
            "asset_id": asset.id,
            "asset_title": asset.title,
            "kind": asset.kind,
            "variation": variation,
        },
    )
    db.commit()
    db.refresh(asset)
    return asset


def approve_asset(db: Session, user: User, asset: Asset) -> Asset:
    campaign = get_campaign(db, asset.campaign_id)
    ensure_mutable(campaign)
    content = load_content(asset)
    errors = validate_content(asset.kind, asset.channel, content)
    if errors:
        raise HTTPException(
            status_code=400,
            detail={"message": "This asset cannot be approved until the issues below are fixed.", "errors": errors},
        )
    asset.status = "approved"
    asset.approved_by_id = user.id
    asset.approved_at = utcnow()
    asset.updated_at = utcnow()
    touch(campaign)
    write_audit(
        db,
        user,
        "approve",
        campaign.id,
        {"type": "asset", "asset_id": asset.id, "asset_title": asset.title, "kind": asset.kind},
    )
    db.commit()
    db.refresh(asset)
    return asset


def launch_campaign(db: Session, user: User, campaign: Campaign, confirmed: bool) -> Campaign:
    if campaign.status == "launched":
        raise HTTPException(status_code=409, detail="This campaign is already launched.")
    if not confirmed:
        raise HTTPException(status_code=400, detail="Launch requires explicit confirmation.")
    if not campaign.assets:
        raise HTTPException(status_code=400, detail="Generate drafts before launching.")
    pending = [asset.title for asset in campaign.assets if asset.status != "approved"]
    if pending:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Every asset must be approved before launch.",
                "errors": [f"Still unapproved: {title}" for title in pending],
            },
        )
    items = []
    for asset in campaign.assets:
        content = load_content(asset)
        items.append(
            {
                "asset_id": asset.id,
                "kind": asset.kind,
                "channel": asset.channel,
                "title": asset.title,
                "headline": content.get("headline") or content.get("title"),
            }
        )
    summary = {
        "note": "Simulated launch. Nothing was sent to Meta, LinkedIn, Google, or an email provider.",
        "items": items,
        "launched_by": user.email,
    }
    campaign.status = "launched"
    campaign.launched_at = utcnow()
    campaign.launch_summary = json.dumps(summary)
    touch(campaign)
    write_audit(
        db,
        user,
        "launch",
        campaign.id,
        {"items": items, "simulated": True},
    )
    db.commit()
    return reload_campaign(db, campaign.id)
