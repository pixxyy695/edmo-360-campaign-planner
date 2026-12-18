from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.deps import get_db, require_marketing
from app.models import User
from app.schemas import AssetOut, AssetUpdate, ValidationResult
from app.services.serialization import asset_out, load_content
from app.services.validation import validate_content
from app.services.workflow import approve_asset, get_asset, regenerate_asset, save_asset

router = APIRouter(prefix="/api/assets", tags=["assets"])


@router.put("/{asset_id}", response_model=AssetOut)
def update_asset(
    asset_id: int,
    body: AssetUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    asset = get_asset(db, asset_id)
    return asset_out(save_asset(db, user, asset, body.content))


@router.post("/{asset_id}/regenerate", response_model=AssetOut)
def post_regenerate(
    asset_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    asset = get_asset(db, asset_id)
    updated = regenerate_asset(db, request.app.state.settings, user, asset)
    return asset_out(updated)


@router.post("/{asset_id}/validate", response_model=ValidationResult)
def post_validate(asset_id: int, db: Session = Depends(get_db), _: User = Depends(require_marketing)):
    asset = get_asset(db, asset_id)
    errors = validate_content(asset.kind, asset.channel, load_content(asset))
    return ValidationResult(valid=not errors, errors=errors)


@router.post("/{asset_id}/approve", response_model=AssetOut)
def post_approve(
    asset_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_marketing),
):
    asset = get_asset(db, asset_id)
    return asset_out(approve_asset(db, user, asset))
