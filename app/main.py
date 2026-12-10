from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Brand, ContentIdea
from .schemas import BrandIn, BrandOut, IdeaIn, IdeaOut, CalendarIn, ScriptIn, InsightsIn
from .security import require_api_key
from .services import make_calendar, make_script, analyze
from .config import settings

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Personal Branding Studio API", version="3.1.0", description="Private API for brand profiles and content workflows")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()], allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["X-API-Key", "Content-Type"])

@app.get("/health")
def health(): return {"status": "ok", "version": "3.1.0"}

@app.post("/brands", response_model=BrandOut)
def create_brand(payload: BrandIn, owner: str = Depends(require_api_key), db: Session = Depends(get_db)):
    obj = Brand(owner_key=owner, **payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/brands", response_model=list[BrandOut])
def list_brands(owner: str = Depends(require_api_key), db: Session = Depends(get_db)):
    return db.scalars(select(Brand).where(Brand.owner_key == owner).order_by(Brand.id.desc())).all()

def owned_brand(brand_id: int, owner: str, db: Session):
    obj = db.scalar(select(Brand).where(Brand.id == brand_id, Brand.owner_key == owner))
    if not obj: raise HTTPException(status_code=404, detail="Brand not found")
    return obj

@app.post("/brands/{brand_id}/ideas", response_model=IdeaOut)
def save_idea(brand_id: int, payload: IdeaIn, owner: str = Depends(require_api_key), db: Session = Depends(get_db)):
    owned_brand(brand_id, owner, db); obj = ContentIdea(brand_id=brand_id, **payload.model_dump()); db.add(obj); db.commit(); db.refresh(obj); return obj

@app.get("/brands/{brand_id}/ideas", response_model=list[IdeaOut])
def list_ideas(brand_id: int, owner: str = Depends(require_api_key), db: Session = Depends(get_db)):
    owned_brand(brand_id, owner, db); return db.scalars(select(ContentIdea).where(ContentIdea.brand_id == brand_id).order_by(ContentIdea.id.desc())).all()

@app.post("/brands/{brand_id}/calendar")
def calendar(brand_id: int, payload: CalendarIn, owner: str = Depends(require_api_key), db: Session = Depends(get_db)):
    brand = owned_brand(brand_id, owner, db); return {"brand_id": brand.id, "brand_name": brand.name, "calendar": make_calendar(payload.days, payload.platforms, payload.posts_per_week)}

@app.post("/scripts/generate")
def generate_script(payload: ScriptIn, owner: str = Depends(require_api_key)):
    return make_script(payload.topic, payload.format, payload.audience, payload.objective, payload.tone)

@app.post("/insights/analyze")
def insights(payload: InsightsIn, owner: str = Depends(require_api_key)):
    return analyze(payload.items)

@app.post("/sheets/export")
def sheets_export(payload: dict, owner: str = Depends(require_api_key)):
    if not settings.google_service_account_json:
        raise HTTPException(status_code=501, detail="Google Sheets integration is not configured")
    try:
        import json
        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build
        credentials = Credentials.from_service_account_info(json.loads(settings.google_service_account_json), scopes=["https://www.googleapis.com/auth/spreadsheets"])
        service = build("sheets", "v4", credentials=credentials)
        spreadsheet_id = payload["spreadsheet_id"]; sheet_name = payload.get("sheet_name", "Content Plan"); rows = payload["rows"]
        result = service.spreadsheets().values().append(spreadsheetId=spreadsheet_id, range=f"'{sheet_name}'!A1", valueInputOption="USER_ENTERED", insertDataOption="INSERT_ROWS", body={"values": rows}).execute()
        return {"status": "exported", "updated": result.get("updates", {}).get("updatedRows", 0)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Sheets export failed: {type(exc).__name__}") from exc
