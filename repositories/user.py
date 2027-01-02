from datetime import UTC, datetime
from sqlite3 import IntegrityError

from fastapi import HTTPException
from loguru import logger
from sqlmodel import Session, select
from starlette.status import HTTP_400_BAD_REQUEST, HTTP_404_NOT_FOUND
from sqlalchemy.exc import IntegrityError, MultipleResultsFound, NoResultFound

from constants.response_message import (
    GENERIC_ERROR,
    USER_ALREADY_EXISTS,
    USER_CREATION_FAILED,
)
from models.user import User, UserProfile
from schemas.user_schema import CreateUserSchema, ResetPasswordSchema
from services.auth import hash_password


class UserRepositories:
    def create_user(self, session: Session, user: CreateUserSchema) -> User:
        profile_stm = select(UserProfile).where(
            UserProfile.email_address == user.email_address
        )
        existing_user = session.exec(profile_stm).first()

        if existing_user:
            logger.error("User already exists")
            session.rollback()
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST, detail=USER_ALREADY_EXISTS
            )

        try:
            hashed_password = hash_password(user.password)
            logger.info("Creating new user...")
            new_user = User(**user.model_dump(), hashed_password=hashed_password)
            session.add(new_user)
            session.flush()
            logger.success("User created.")

            logger.info("Creating user profile...")
            new_profile = UserProfile(**user.model_dump())
            new_profile.user_id = new_user.id
            session.add(new_profile)
            session.flush()
            logger.success("User profile created.")

            return new_user

        except IntegrityError as e:
            session.rollback()
            logger.error(e)
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST, detail=USER_CREATION_FAILED
            )
        except Exception as e:
            session.rollback()
            logger.error(e)
            raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=GENERIC_ERROR)

    def reset_password(
        self, session: Session, user: User, reset_password: ResetPasswordSchema
    ):
        try:
            user.hashed_password = hash_password(
                reset_password.new_password.get_secret_value()
            )
            user.password_change_on = datetime.now(tz=UTC)
            session.add(user)
            session.flush()
            return user
        except Exception as e:
            session.rollback()
            logger.error(e)
            raise HTTPException(status_code=HTTP_400_BAD_REQUEST, detail=GENERIC_ERROR)

    def get_user_profile(self, session: Session, user_id):
        logger.info("[Repositories] - Get user profile")
        state = select(User).where(User.id == user_id)

        try:
            logger.info("Retrieving user profile...")
            user: User = session.exec(state).one()
            logger.success("User profile retrieved")

            return user
        except MultipleResultsFound as e:
            session.rollback()
            logger.error(e)
            raise HTTPException(
                status_code=HTTP_400_BAD_REQUEST,
                detail="Multiple user ids found. User id: " + user_id,
            )
        except NoResultFound as e:
            session.rollback()
            logger.error(e)
            raise HTTPException(
                status_code=HTTP_404_NOT_FOUND,
                detail=f"User with ID: {user_id} not found",
            )
