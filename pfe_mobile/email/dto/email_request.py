from pydantic import BaseModel, EmailStr
from typing import Optional


class EmailBase(BaseModel):
    supervisor_id: int
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None


class CreateEmailRequest(EmailBase):
    actor: str


class UpdateEmailRequest(EmailBase):
    actor: str