from pydantic import BaseModel
from typing import Optional



class SectorBase(BaseModel):
    name: str
    description: Optional[str] = None




class CreateSectorRequest(SectorBase):
    actor:str




class UpdateSectorRequest(SectorBase):
    actor:str
