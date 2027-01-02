from uuid import UUID


from loguru import logger
from pydantic import ValidationError
from sqlmodel import Session

from config.database import DBConn
from mappers.user_profile_mapper import to_user_profile_mapper
from repositories.user import User, UserRepositories
from schemas.user_schema import CreateUserSchema
from services.auth import decode_jwt
from utils.custom_log import log


class UserService:
    def __init__(self, db: DBConn) -> None:
        self.db = db
        self.session = self.db.get_session()
        self.user_repo = UserRepositories()

    def create_user(self, user: CreateUserSchema) -> User:
        logger.info("create_user service")
        log("user.create", action="create_user", stage="START")

        with (
            Session(
                self.db.get_engine(),
                expire_on_commit=False,
            ) as session,
            session.begin(),
        ):
            try:
                logger.info("Model validate")
                CreateUserSchema.model_validate(user)

            except ValidationError as e:
                for err in e.errors():
                    logger.error(err)
                    field = err.get("loc", [None])[0]
                    context = err.get("ctx", {})
                    reason = context.get("reason", "Validation error occurred")
                    if field == "email":
                        raise ValueError(reason)

            new_user = self.user_repo.create_user(session, user)
            logger.success("New user created.")

            return new_user

    def get_user_profile(self, user_id: UUID):
        logger.info("Get user profile service")
        log("user.profile", action="get_user_profle", stage="START")

        if type(user_id) is not UUID:
            raise ValueError("Invalid user_id")

        user: User | None = self.user_repo.get_user_profile(self.session, user_id)

        user_profile = to_user_profile_mapper(user)

        return user_profile
