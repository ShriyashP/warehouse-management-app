from fastapi import FastAPI, Depends, HTTPException, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional

from . import crud, models, schemas
from .database import SessionLocal, engine, get_db

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Warehouse Management System")

# Setup templates and static files
templates = Jinja2Templates(directory="warehouse_app/templates")

try:
    app.mount("/static", StaticFiles(directory="warehouse_app/static"), name="static")
except:
    pass  # Static directory might not exist

# Initialize slots on startup
@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        crud.create_initial_slots(db)
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    recent_parts = crud.get_recent_parts(db, limit=5)
    all_parts = crud.get_all_parts(db)
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request, 
            "recent_parts": recent_parts,
            "all_parts": all_parts
        }
    )

@app.post("/add-part")
async def add_part(
    request: Request,
    part_number: str = Form(...),
    length: float = Form(...),
    width: float = Form(...),
    height: float = Form(...),
    weight: float = Form(...),
    category: str = Form(...),
    quantity: int = Form(...),
    db: Session = Depends(get_db)
):
    try:
        # Check if part already exists
        existing_part = crud.get_part_by_number(db, part_number)
        if existing_part:
            recent_parts = crud.get_recent_parts(db, limit=5)
            all_parts = crud.get_all_parts(db)
            return templates.TemplateResponse(
                "index.html",
                {
                    "request": request,
                    "error": f"Part number {part_number} already exists!",
                    "recent_parts": recent_parts,
                    "all_parts": all_parts
                }
            )
        
        part_data = schemas.PartCreate(
            part_number=part_number,
            length=length,
            width=width,
            height=height,
            weight=weight,
            category=category,
            quantity=quantity
        )
        
        new_part = crud.create_part(db, part_data)
        return RedirectResponse(url="/?success=1", status_code=303)
        
    except ValueError as e:
        recent_parts = crud.get_recent_parts(db, limit=5)
        all_parts = crud.get_all_parts(db)
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": str(e),
                "recent_parts": recent_parts,
                "all_parts": all_parts
            }
        )

@app.get("/parts", response_class=HTMLResponse)
async def list_parts(request: Request, db: Session = Depends(get_db)):
    parts = crud.get_parts(db, limit=50)
    return templates.TemplateResponse("parts.html", {"request": request, "parts": parts})

@app.get("/search-part")
async def search_part(
    request: Request,
    part_number: str,
    db: Session = Depends(get_db)
):
    if not part_number.strip():
        recent_parts = crud.get_recent_parts(db, limit=5)
        all_parts = crud.get_all_parts(db)
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": "Please enter a part number to search",
                "recent_parts": recent_parts,
                "all_parts": all_parts
            }
        )
    
    part = crud.get_part_by_number(db, part_number.strip())
    recent_parts = crud.get_recent_parts(db, limit=5)
    all_parts = crud.get_all_parts(db)
    
    if part:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "found_part": part,
                "recent_parts": recent_parts,
                "all_parts": all_parts
            }
        )
    else:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": f"Part number '{part_number}' not found in warehouse",
                "recent_parts": recent_parts,
                "all_parts": all_parts
            }
        )

# API endpoints
@app.post("/api/parts/", response_model=schemas.Part)
def create_part_api(part: schemas.PartCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_part(db=db, part=part)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/parts/", response_model=list[schemas.Part])
def read_parts_api(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    parts = crud.get_parts(db, skip=skip, limit=limit)
    return parts