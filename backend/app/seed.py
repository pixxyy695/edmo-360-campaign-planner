from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password

# Fictional Connected University staff. Passwords are demo-only.
DEMO_USERS = (
    {
        "full_name": "Marketing Demo",
        "email": "marketing@example.edu",
        "password": "Marketing123!",
        "role": "marketing",
    },
    {
        "full_name": "Admissions Advisor",
        "email": "advisor@example.edu",
        "password": "Advisor123!",
        "role": "advisor",
    },
)


def seed_users(db: Session) -> None:
    for item in DEMO_USERS:
        exists = db.scalar(select(User).where(User.email == item["email"]))
        if exists:
            continue
        db.add(
            User(
                full_name=item["full_name"],
                email=item["email"],
                password_hash=hash_password(item["password"]),
                role=item["role"],
            )
        )
    db.commit()
