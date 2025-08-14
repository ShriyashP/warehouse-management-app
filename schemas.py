from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class PartBase(BaseModel):
    part_number: str
    length: float
    width: float
    height: float
    weight: float
    category: str
    quantity: int

class PartCreate(PartBase):
    pass

class SlotBase(BaseModel):
    slot_number: str
    section: str
    available: bool = True

class Slot(SlotBase):
    id: int
    
    class Config:
        from_attributes = True

class Part(PartBase):
    id: int
    created_at: datetime
    slot: Optional[Slot] = None
    
    class Config:
        from_attributes = True