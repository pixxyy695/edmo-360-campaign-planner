import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.deps import get_db, require_marketing
from app.models import AuditLog, User
from app.schemas import AuditLogOut

router = APIRouter(prefix="/api/audit-logs", tags=["audit"])


@router.get("", response_model=list[AuditLogOut])
def list_audit_logs(
    campaign_id: int | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_marketing),
):
    query = select(AuditLog).options(selectinload(AuditLog.user), selectinload(AuditLog.campaign)).order_by(AuditLog.id.desc())
    if campaign_id is not None:
        query = query.where(AuditLog.campaign_id == campaign_id)
    rows = db.scalars(query.limit(300)).all()
    results = []
    for row in rows:
        try:
            details = json.loads(row.details or "{}")
        except json.JSONDecodeError:
            details = {}
        if not isinstance(details, dict):
            details = {"value": details}
        results.append(
            AuditLogOut(
                id=row.id,
                user_id=row.user_id,
                user_email=row.user.email,
                user_name=row.user.full_name,
                campaign_id=row.campaign_id,
                campaign_title=row.campaign.title if row.campaign else None,
                action=row.action,
                details=details,
                created_at=row.created_at,
            )
        )
    return results
