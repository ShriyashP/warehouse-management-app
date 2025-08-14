from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Slot(Base):
    __tablename__ = "slots"
    
    id = Column(Integer, primary_key=True, index=True)
    slot_number = Column(String, unique=True, index=True)
    section = Column(String, index=True)  # Size section (XS, S, M, L, XL, XXL)
    available = Column(Boolean, default=True)
    
    # Relationship
    parts = relationship("Part", back_populates="slot")

class Part(Base):
    __tablename__ = "parts"
    
    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String, unique=True, index=True)
    length = Column(Float)
    width = Column(Float)
    height = Column(Float)
    weight = Column(Float)
    category = Column(String, index=True)
    quantity = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Foreign key
    slot_id = Column(Integer, ForeignKey("slots.id"))
    
    # Relationship
    slot = relationship("Slot", back_populates="parts")