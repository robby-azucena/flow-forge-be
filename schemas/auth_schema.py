from pydantic import BaseModel, EmailStr, Field, SecretStr


class UserLoginSchema(BaseModel):
    email_address: EmailStr = Field("Enter email address")
    password: SecretStr = Field(...)

    class Config:
        json_schema_extra = {"example": {"email_address": "admin", "password": ""}}


class RefreshTokenSchema(BaseModel):
    refresh_token: str = Field("Enter refresh token")

    class Config:
        json_schema_extra = {
            "example": {
                "refresh_token": "",
            }
        }
