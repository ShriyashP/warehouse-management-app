def calculate_part_size_section(length: float, width: float, height: float) -> str:
    """
    Calculate which size section a part belongs to based on dimensions.
    Returns section code: XS, S, M, L, XL, XXL
    """
    # Calculate volume in cubic millimeters
    volume = length * width * height
    
    # Get the largest dimension
    max_dimension = max(length, width, height)
    
    # Size classification based on volume and max dimension
    if volume <= 1000 and max_dimension <= 50:  # Very small parts
        return "XS"
    elif volume <= 10000 and max_dimension <= 100:  # Small parts
        return "S"
    elif volume <= 100000 and max_dimension <= 300:  # Medium parts
        return "M"
    elif volume <= 1000000 and max_dimension <= 600:  # Large parts
        return "L"
    elif volume <= 10000000 and max_dimension <= 1200:  # Extra large parts
        return "XL"
    else:  # Very large parts
        return "XXL"

def find_available_slot(db, part_section: str):
    """
    Find the first available slot in the appropriate section for a part.
    """
    from .models import Slot
    
    # Try to find an available slot in the same section first
    slot = db.query(Slot).filter(
        Slot.section == part_section,
        Slot.available == True
    ).first()
    
    # If no slot available in the preferred section, find any available slot
    if not slot:
        slot = db.query(Slot).filter(Slot.available == True).first()
    
    return slot

# warehouse_app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from .warehouse import calculate_part_size_section, find_available_slot

def create_part(db: Session, part: schemas.PartCreate):
    # Calculate which section this part should go to
    part_section = calculate_part_size_section(part.length, part.width, part.height)
    
    # Find available slot
    slot = find_available_slot(db, part_section)
    
    if not slot:
        raise ValueError("No available slots in warehouse")
    
    # Create the part
    db_part = models.Part(**part.dict(), slot_id=slot.id)
    
    # Mark slot as unavailable
    slot.available = False
    
    db.add(db_part)
    db.commit()
    db.refresh(db_part)
    
    return db_part

def get_parts(db: Session, skip: int = 0, limit: int = 50):
    return db.query(models.Part).order_by(models.Part.created_at.desc()).offset(skip).limit(limit).all()

def get_all_parts(db: Session):
    return db.query(models.Part).order_by(models.Part.part_number).all()

def get_part_by_number(db: Session, part_number: str):
    return db.query(models.Part).filter(models.Part.part_number == part_number).first()

def get_recent_parts(db: Session, limit: int = 10):
    return db.query(models.Part).order_by(models.Part.created_at.desc()).limit(limit).all()

def create_initial_slots(db: Session):
    """Create initial slots organized by sections if they don't exist"""
    from .models import Slot
    
    # Check if slots already exist
    existing_slots = db.query(Slot).first()
    if existing_slots:
        return
    
    # Define sections and number of slots per section
    sections = {
        "XS": 15,  # Extra Small parts
        "S": 20,   # Small parts  
        "M": 25,   # Medium parts
        "L": 20,   # Large parts
        "XL": 15,  # Extra Large parts
        "XXL": 5   # Extra Extra Large parts
    }
    
    slot_counter = 1
    
    for section, count in sections.items():
        for i in range(1, count + 1):
            slot = Slot(
                slot_number=f"{section}-{i:03d}",
                section=section,
                available=True
            )
            db.add(slot)
            slot_counter += 1
    
    db.commit()
