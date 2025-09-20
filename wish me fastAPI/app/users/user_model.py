from uuid import UUID
from datetime import date, datetime

from pydantic import BaseModel, EmailStr, ConfigDict

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: UUID
    name: str | None = None
    email: EmailStr| None = None
    phone: str | None = None
    dob: date | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

class PasswordUpdateRequest(BaseModel):
       current_password: str
       new_password: str
       confirm_password: str
