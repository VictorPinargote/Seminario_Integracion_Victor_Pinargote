# app/presentation/api/schemas/email.py
from pydantic import BaseModel, ConfigDict, Field


class SendNotificationRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"subject": "Nueva promoción", "message": "Esta semana hay descuentos en teclados."}
            ]
        }
    )

    subject: str = Field(max_length=200)
    message: str
    user_id: int | None = None


class SendNotificationResponse(BaseModel):
    detail: str
    sent: int
    failed: int
