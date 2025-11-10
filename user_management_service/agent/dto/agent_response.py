from pydantic import BaseModel


class AgentResponse(BaseModel):
    id: int
    email: str
    fullName: str
    phoneNumber: str
    cin: int
    sector_id: int
    role_id: int

    class Config:
        from_attributes = True
