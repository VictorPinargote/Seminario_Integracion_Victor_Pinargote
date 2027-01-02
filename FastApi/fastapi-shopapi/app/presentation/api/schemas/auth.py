# app/presentation/api/schemas/auth.py
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterIn(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "username": "maria",
                    "email": "maria@example.com",
                    "password": "clave-de-ejemplo",
                    "password2": "clave-de-ejemplo",
                }
            ]
        }
    )

    username: str = Field(max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    password2: str


class LoginIn(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"username": "maria", "password": "clave-de-ejemplo"}]}
    )

    username: str
    password: str


class TokenResponse(BaseModel):
    access: str
    refresh: str
    user_id: int
    username: str
    email: str
    is_staff: bool


class TokenRefreshIn(BaseModel):
    refresh: str


class TokenRefreshOut(BaseModel):
    access: str
    refresh: str


class TokenVerifyIn(BaseModel):
    token: str


class LogoutIn(BaseModel):
    refresh: str | None = None
