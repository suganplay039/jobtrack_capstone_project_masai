import os
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai import follow_up_draft
from app.database import SessionLocal, create_db_and_tables, get_db
from app.models import Application, Company
from app.schemas import (
    STATUSES,
    ApplicationCreate,
    ApplicationRead,
    ApplicationUpdate,
    CompanyCreate,
    CompanyRead,
    FollowUpRequest,
    FollowUpResponse,
    StatsRead,
    Status,
)
from app.seed_data import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    with SessionLocal() as db:
        seed_database(db)
    yield


app = FastAPI(title="JobTrack API", lifespan=lifespan)

origins = [
    o.strip().rstrip("/")
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- Helpers ----

def to_read(a: Application) -> ApplicationRead:
    return ApplicationRead(
        id=a.id,
        company_id=a.company_id,
        company_name=a.company.name,
        role=a.role,
        status=a.status,
        applied_on=a.applied_on,
        salary_lpa=a.salary_lpa,
        notes=a.notes,
    )


def get_application_or_404(db: Session, app_id: int) -> Application:
    a = db.get(Application, app_id)
    if a is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return a


# ---- Health ----

@app.get("/health")
def health():
    return {"status": "ok"}


# ---- Companies ----

@app.get("/companies", response_model=List[CompanyRead])
def list_companies(db: Session = Depends(get_db)):
    return db.scalars(select(Company).order_by(Company.name)).all()


@app.post("/companies", response_model=CompanyRead, status_code=201)
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)):
    exists = db.scalar(
        select(Company.id).where(func.lower(Company.name) == payload.name.lower())
    )
    if exists:
        raise HTTPException(status_code=409, detail="Company already exists")
    company = Company(name=payload.name, city=payload.city)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


# ---- Applications ----

@app.get("/applications", response_model=List[ApplicationRead])
def list_applications(
    status: Optional[Status] = None,
    company_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = select(Application)
    if status is not None:
        query = query.where(Application.status == status)
    if company_id is not None:
        query = query.where(Application.company_id == company_id)
    query = query.order_by(Application.applied_on.desc(), Application.id.desc())
    return [to_read(a) for a in db.scalars(query).all()]


@app.get("/applications/{app_id}", response_model=ApplicationRead)
def get_application(app_id: int, db: Session = Depends(get_db)):
    return to_read(get_application_or_404(db, app_id))


@app.post("/applications", response_model=ApplicationRead, status_code=201)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    if db.get(Company, payload.company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found")
    a = Application(**payload.model_dump())
    db.add(a)
    db.commit()
    db.refresh(a)
    return to_read(a)


@app.put("/applications/{app_id}", response_model=ApplicationRead)
def update_application(
    app_id: int, payload: ApplicationUpdate, db: Session = Depends(get_db)
):
    a = get_application_or_404(db, app_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(a, key, value)
    db.commit()
    db.refresh(a)
    return to_read(a)


@app.delete("/applications/{app_id}", status_code=204)
def delete_application(app_id: int, db: Session = Depends(get_db)):
    a = get_application_or_404(db, app_id)
    db.delete(a)
    db.commit()
    return Response(status_code=204)


# ---- Stats ----

@app.get("/stats", response_model=StatsRead)
def get_stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Application.id)))

    by_status = {s: 0 for s in STATUSES}
    rows = db.execute(
        select(Application.status, func.count(Application.id)).group_by(Application.status)
    ).all()
    for status, count in rows:
        by_status[status] = count

    # One query: join + GROUP BY, sorted by count desc then name.
    count_col = func.count(Application.id)
    per_company = db.execute(
        select(Company.name, count_col)
        .join(Application, Application.company_id == Company.id)
        .group_by(Company.id, Company.name)
        .order_by(count_col.desc(), Company.name)
    ).all()

    avg_offer = db.scalar(
        select(func.avg(Application.salary_lpa)).where(Application.status == "offer")
    )

    return {
        "total": total,
        "by_status": by_status,
        "per_company": [{"company": n, "applications": c} for n, c in per_company],
        "avg_offer_lpa": round(float(avg_offer), 2) if avg_offer is not None else None,
    }


# ---- AI follow-up ----

@app.post("/ai/follow-up", response_model=FollowUpResponse)
def ai_follow_up(payload: FollowUpRequest, db: Session = Depends(get_db)):
    a = get_application_or_404(db, payload.application_id)
    source, draft = follow_up_draft(a, payload.tone)
    return {"application_id": a.id, "source": source, "draft": draft}
