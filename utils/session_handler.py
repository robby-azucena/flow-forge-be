import json
import time
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, Request
from loguru import logger
import redis
from cryptography.fernet import Fernet

from config.settings import settings
from constants.auth import SESSION_ID

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_MINUTES = 1440
PASSWORD_EXPIRY_DAYS = 90
SESSION_EXPIRY = 60 * 60 * 24  # 1 day


def get_expiration_session(token_name: Literal["access", "refresh"]):
    current_time = time.time()

    if token_name == "access":
        return current_time + (ACCESS_TOKEN_EXPIRE_MINUTES * 60)

    return current_time + (REFRESH_TOKEN_EXPIRE_MINUTES * 60)


fernet = Fernet(settings.FERNET_KEY)


def session_handler(app: FastAPI):
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    logger.info("Redis Connected.")

    @app.middleware("http")
    async def redis_session_middleware(request: Request, call_next):
        logger.info("Access middleware")

        session_id = request.cookies.get(SESSION_ID)
        if not session_id:
            logger.info(f"Creating {SESSION_ID}")

            session_id = str(uuid4())
            logger.info(f"Sessiond: {session_id}")
            request.state.session = {SESSION_ID: session_id}
        else:
            logger.info(f"Has {SESSION_ID}")

            session_data = redis_client.get(session_id)

            try:
                request.state.session = json.loads(session_data) if session_data else {}
            except json.JSONDecodeError:
                logger.error("Session handler error")
                request.state.session = {}

            request.state.session[SESSION_ID] = session_id

        response = await call_next(request)

        redis_client.setex(
            session_id, SESSION_EXPIRY, json.dumps(request.state.session)
        )

        logger.info(session_id)

        response.set_cookie(
            session_id,
            httponly=True,
            secure=True,
            samesite="none",
            max_age=SESSION_EXPIRY,
        )

        return response


def encrypt_session_data(data: dict) -> str:
    logger.info("Encrypt session")
    json_data = json.dumps(data)
    encrypted = fernet.encrypt(json_data.encode())
    return encrypted.decode()


def decrypt_session_data(token: str) -> dict:
    logger.info("Decrypt session")

    decrypted = fernet.decrypt(token.encode())
    return json.loads(decrypted)
