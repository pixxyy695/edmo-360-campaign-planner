from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.deps import get_db, require_marketing
from app.models import Campaign, User, utcnow
from app.schemas import (
    CampaignCreate,
    CampaignOut,
    CampaignSummary,
    LaunchRequest,
    RecommendationUpdate,
)
from app.services.serialization import campaign_out, campaign_summary
from app.services.workflow import (
    approve_plan,
    generate_assets,
    generate_recommendation_rows,
    get_campaign,
    launch_campaign,
    update_recommendations,
)

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignOut, status_code=201)
def create_campaign(
    body: CampaignCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    campaign = Campaign(
        owner_id=user.id,
        event_type=body.event_type,
        program=body.program,
        title=body.title,
        event_date=body.event_date.isoformat(),
        event_time=body.event_time,
        target_audience=body.target_audience,
        registration_goal=body.registration_goal,
        paid_budget=round(float(body.paid_budget), 2),
        status="draft",
        created_at=utcnow(),
        updated_at=utcnow(),
    )
    db.add(campaign)
    db.commit()
    return campaign_out(get_campaign(db, campaign.id))


@router.get("", response_model=list[CampaignSummary])
def list_campaigns(db: Session = Depends(get_db), _: User = Depends(require_marketing)):
    rows = db.scalars(
        select(Campaign)
        .options(selectinload(Campaign.recommendations))
        .order_by(Campaign.updated_at.desc())
    ).all()
    return [campaign_summary(row) for row in rows]


@router.get("/{campaign_id}", response_model=CampaignOut)
def read_campaign(campaign_id: int, db: Session = Depends(get_db), _: User = Depends(require_marketing)):
    return campaign_out(get_campaign(db, campaign_id))


@router.post("/{campaign_id}/recommendations", response_model=CampaignOut)
def create_recommendations(
    campaign_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_marketing),
):
    campaign = get_campaign(db, campaign_id)
    return campaign_out(generate_recommendation_rows(db, campaign))


@router.put("/{campaign_id}/recommendations", response_model=CampaignOut)
def put_recommendations(
    campaign_id: int,
    body: RecommendationUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_marketing),
):
    campaign = get_campaign(db, campaign_id)
    return campaign_out(update_recommendations(db, campaign, body.recommendations))


@router.post("/{campaign_id}/approve-plan", response_model=CampaignOut)
def post_approve_plan(
    campaign_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    campaign = get_campaign(db, campaign_id)
    return campaign_out(approve_plan(db, user, campaign))


@router.get("/{campaign_id}/assets")
def list_assets(campaign_id: int, db: Session = Depends(get_db), _: User = Depends(require_marketing)):
    campaign = get_campaign(db, campaign_id)
    detail = campaign_out(campaign)
    return detail.assets


@router.post("/{campaign_id}/assets/generate", response_model=CampaignOut)
def post_generate_assets(
    campaign_id: int,
    request: Request,
    db: Session = Depends(get_db),
    _: User = Depends(require_marketing),
):
    campaign = get_campaign(db, campaign_id)
    return campaign_out(generate_assets(db, request.app.state.settings, campaign))


@router.post("/{campaign_id}/launch", response_model=CampaignOut)
def post_launch(
    campaign_id: int,
    body: LaunchRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    campaign = get_campaign(db, campaign_id)
    return campaign_out(launch_campaign(db, user, campaign, body.confirmed))
