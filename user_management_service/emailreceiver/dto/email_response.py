from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class EmailResponse(BaseModel):
    id: int
    supervisor_id: Optional[int]
    sector_id: Optional[int]
    email: str
    full_name: str
    phone_number: Optional[str]
    ip_address: Optional[str]
    actor: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True