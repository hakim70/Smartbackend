from pydantic import BaseModel




class CameraResponse(BaseModel):
    id: int
    url: str
    referance: str
    model: str
    activated: bool
    sector_id: int

    class Config:
        from_attributes = True
