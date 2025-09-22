from datetime import datetime, date
from pydantic import BaseModel, EmailStr, field_validator
from uuid import UUID

class RegisterUserRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    dob: date
    phone_number: str

    @field_validator("dob", mode="before")
    def validate_dob(cls, v):
        if isinstance(v, date):
            parsed = v
        else:
            if not isinstance(v, str):
                raise ValueError("dob must be a string like 'Jul-15-2000' or '2000-07-15'")
            s = v.strip()
            s_dash = s.replace("/", "-")
            s_norm = s_dash.title() 

            formats = (
                "%b-%d-%Y",  
                "%d-%b-%Y",  
                "%Y-%m-%d",    
                "%d-%m-%Y",   
                "%m-%d-%Y",  
            )

            for fmt in formats:
                try:
                    parsed = datetime.strptime(s_norm, fmt).date()
                    break
                except ValueError:
                    continue
            else:
                raise ValueError(
                    "dob must match one of: 'Jul-15-2000', '15-Jul-2000', '2000-07-15', "
                    "'15-07-2000', or '07-15-2000'"
                )
        today = date.today()
        if parsed > today:
            raise ValueError("dob cannot be in the future")
        if parsed.year < 1900:
            raise ValueError("dob year must be >= 1900")
    
        return parsed


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: str | None = None

    def get_uuid(self) -> UUID | None:
        return UUID(self.user_id) if self.user_id else None

class TokenPair(Token):
    refresh_token: str

class RefreshRequest(BaseModel):    
    refresh_token: str
class PasswordUpdateRequest(BaseModel):
       current_password: str
       new_password: str
       confirm_password: str