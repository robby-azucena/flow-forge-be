from fastapi import FastAPI
from fastapi.params import Depends

from config.cors import setup_cors
from config.database import db, settings
from config.routes import register_routes

app = FastAPI(
    title="FlowForge",
    dependencies=[Depends(db.get_session)],
    redirect_slashes=True,
    docs_url="/docs" if settings.DEV_MODE else None,
    redoc_url="/redocs" if settings.DEV_MODE else None,
    openapi_url="/openapi.json" if settings.DEV_MODE else None,
)

setup_cors(app)
register_routes(app)
