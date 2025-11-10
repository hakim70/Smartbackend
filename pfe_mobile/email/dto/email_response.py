from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EmailResponse(BaseModel):
    id: int
    supervisor_id: int
    email: str
    full_name: str
    phone_number: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True