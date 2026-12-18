from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.database import Base, make_engine, make_session_factory
from app.routers import assets, audit, auth, campaigns
from app.seed import seed_users


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine = make_engine(settings.database_url)
    session_factory = make_session_factory(engine)
    Base.metadata.create_all(bind=engine)
    with session_factory() as db:
        seed_users(db)

    app = FastAPI(title="EDMO 360 Campaign Planner", version="1.0.0")
    app.state.settings = settings
    app.state.session_factory = session_factory

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list or ["http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(campaigns.router)
    app.include_router(assets.router)
    app.include_router(audit.router)

    @app.get("/api/health")
    def health():
        provider = (settings.text_provider or "auto").lower()
        using_template = provider == "template" or not settings.llm_api_key.strip()
        return {
            "status": "ok",
            "text_generator": "template" if using_template else "llm",
        }

    return app


app = create_app()
