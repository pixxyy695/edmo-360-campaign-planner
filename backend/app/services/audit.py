import json

from sqlalchemy.orm import Session

from app.models import AuditLog, User, utcnow


def write_audit(
    db: Session,
    user: User,
    action: str,
    campaign_id: int | None,
    details: dict,
) -> AuditLog:
    entry = AuditLog(
        user_id=user.id,
        campaign_id=campaign_id,
        action=action,
        details=json.dumps(details),
        created_at=utcnow(),
    )
    db.add(entry)
    return entry
