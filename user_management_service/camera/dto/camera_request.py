from pydantic import BaseModel




class CameraBase(BaseModel):
    url: str
    referance: str
    model: str
    sector_id: int



class CreateCameraRequest(CameraBase):
    actor:str




class UpdateCameraRequest(CameraBase):
    actor:str
