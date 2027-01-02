from uuid import UUID

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from loguru import logger
from pwdlib import PasswordHash
from sqlalchemy import ScalarResult
from sqlmodel import Session, select
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_404_NOT_FOUND,
)
from sqlalchemy.exc import SQLAlchemyError

from config.database import db
from constants.response_message import (
    FAILED_VALIDATE_CREDS,
    INVALID_AUTH_CODE,
    INVALID_AUTH_SCHEME,
    INVALID_CRED,
    INVALID_TOKEN,
    USER_NOT_FOUND,
)
from models.user import User
from utils.jwt_handler import decode_jwt
from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.status import HTTP_403_FORBIDDEN

password_hash = PasswordHash.recommended()


# ANCHOR - Get user by id
def get_user_by_user_id(session: Session, user_id: str) -> ScalarResult[User]:
    try:
        logger.info("Get user_id: " + user_id)
        return session.exec(select(User).where(User.id == user_id))
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=HTTP_404_NOT_FOUND, detail=USER_NOT_FOUND)


# ANCHOR - Get user by email
def get_user_by_email(session: Session, email_address: str):
    logger.info("Get user by email")
    try:
        logger.info(f"Email: {email_address}")
        return session.exec(
            select(User).where(User.email_address == email_address)
        ).first()
    except SQLAlchemyError as e:
        logger.error(f"SQLAlchemyError:\n{e}")

        session.rollback()
        raise


# ANCHOR - Verify password
def verify_password(password: str, hashed_password: str):
    logger.info("Verifying password...")
    return password_hash.verify(password, hashed_password)


# ANCHOR - Hash password
def hash_password(password: str):
    logger.info("Hashing password...")

    return password_hash.hash(password)


# ANCHOR - Auth user
def authenticate_user(email_address: str, password: str, session_id: str):
    logger.info("Authenticate user")

    with Session(db.get_engine()) as session, session.begin():
        logger.info("Session begin")

        user = get_user_by_email(session, email_address)

        if not user or not verify_password(password, user.hashed_password):
            logger.error(INVALID_CRED)
            raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail=INVALID_CRED)

        user.session_id = session_id
        logger.info("Authenticated")

        session.flush()
        session.refresh(user)
        return user.id


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    cred_exception = HTTPException(
        status_code=HTTP_401_UNAUTHORIZED,
        detail=FAILED_VALIDATE_CREDS,
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_jwt(token)
    if payload is None:
        raise cred_exception

    user_id = payload.get("sub")
    if not isinstance(user_id, str):
        raise cred_exception

    try:
        user_id = UUID(user_id)
    except ValueError:
        raise cred_exception

    try:
        with Session(db.get_engine()) as session:
            user = session.get(User, user_id)
            if user is None:
                raise cred_exception
            return user
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=str(e))


class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True) -> None:
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        logger.info("Check JWT Bearer")
        credentials: HTTPAuthorizationCredentials | None = await super().__call__(
            request
        )

        if credentials is None:
            logger.error("Credential is None")
            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN, detail=INVALID_AUTH_CODE
            )

        if credentials.scheme.lower() != "bearer":
            logger.error(INVALID_AUTH_SCHEME)

            raise HTTPException(
                status_code=HTTP_403_FORBIDDEN, detail=INVALID_AUTH_SCHEME
            )

        payload = decode_jwt(credentials.credentials)

        if payload is None:
            raise HTTPException(status_code=403, detail=INVALID_TOKEN)

        request.state.user = payload["sub"]
        return credentials
