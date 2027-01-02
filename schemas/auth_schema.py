from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr


class UserLoginSchema(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email_address": "admin@example.com",
                "password": "SecurePassword123",
            }
        }
    )

    email_address: EmailStr = Field(description="Enter your email address.")

    password: SecretStr = Field(description="Enter your password.")


class RefreshTokenSchema(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"example": {"refresh_token": "your-refresh-token"}}
    )

    refresh_token: str = Field(description="Enter your refresh token.")
