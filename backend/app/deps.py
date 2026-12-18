from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models import User
from app.security import decode_access_token

bearer = HTTPBearer(auto_error=False)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request):
    db: Session = request.app.state.session_factory()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Sign in required.")
    settings = request.app.state.settings
    try:
        user_id = decode_access_token(credentials.credentials, settings)
    except ValueError:
        raise HTTPException(status_code=401, detail="Sign in required.") from None
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in required.")
    return user


def require_marketing(user: User = Depends(get_current_user)) -> User:
    if user.role != "marketing":
        raise HTTPException(
            status_code=403,
            detail="Admissions advisors cannot use the campaign planner.",
        )
    return user
