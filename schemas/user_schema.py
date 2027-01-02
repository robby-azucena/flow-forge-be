import re
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    SecretStr,
    field_validator,
    model_validator,
)
from sqlmodel import Field
from schemas.response_schema import ResponseSchema

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from constants.auth import (
    PASSWORD_ALLOWED_CHARACTERS,
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
)


class CreateUserSchema(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(
        default="John", min_length=2, max_length=50, description="User's first name."
    )

    last_name: str = Field(
        default="Doe", min_length=2, max_length=50, description="User's last name."
    )

    email_address: EmailStr = Field(
        default="john.doe@gmail.com", description="User's email address."
    )

    password: str = Field(..., min_length=8, description="User's password.")

    confirm_password: str = Field(
        ..., min_length=8, description="Confirm user's password."
    )


class ResetPasswordSchema(BaseModel):
    new_password: SecretStr
    confirm_password: SecretStr

    @staticmethod
    @field_validator("new_password", mode="before")
    def new_password_validator(v):
        if isinstance(v, SecretStr):
            password = v.get_secret_value()
        elif isinstance(v, str):
            password = v
        else:
            raise ValueError("Password must be a string")

        if len(password) < PASSWORD_MIN_LENGTH:
            raise ValueError("Password must be at least 8 characters long")
        if len(password) > PASSWORD_MAX_LENGTH:
            raise ValueError("Password must not exceed 64 characters")

        if not re.fullmatch(r"[" + PASSWORD_ALLOWED_CHARACTERS + "]+", password):
            raise ValueError("Password contains invalid characters")

        return SecretStr(password)

    @model_validator(mode="after")
    def check_is_password_match(self):
        if (
            self.new_password.get_secret_value()
            != self.confirm_password.get_secret_value()
        ):
            raise ValueError("Password does not match")
        return self


class UserProfileResponseSchema(ResponseSchema):
    id: UUID
    email_address: EmailStr
    first_name: str
    last_name: str
    is_active: bool
