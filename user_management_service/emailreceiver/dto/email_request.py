from pydantic import BaseModel
from typing import Optional

class CreateEmailRequest(BaseModel):
    supervisor_id: Optional[int]
    sector_id: Optional[int]
    email: str
    full_name: str
    phone_number: Optional[str]
    ip_address: Optional[str]
    actor: str

class UpdateEmailRequest(BaseModel):
    supervisor_id: Optional[int]
    sector_id: Optional[int]
    email: str
    full_name: str
    phone_number: Optional[str]
    ip_address: Optional[str]
    actor: str