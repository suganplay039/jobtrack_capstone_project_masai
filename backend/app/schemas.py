from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Status = Literal["applied", "interviewing", "offer", "rejected"]
STATUSES = ("applied", "interviewing", "offer", "rejected")
Tone = Literal["formal", "friendly"]


# ---- Companies ----

class CompanyCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=1, max_length=80)
    city: str = Field(..., min_length=1, max_length=60)


class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    city: str


# ---- Applications ----

class ApplicationCreate(BaseModel):
    company_id: int
    role: str = Field(..., min_length=2, max_length=120)
    status: Status = "applied"
    applied_on: date
    salary_lpa: Optional[float] = Field(None, gt=0)
    notes: str = Field("", max_length=500)


class ApplicationUpdate(BaseModel):
    """Partial update: only the fields that are sent change."""

    role: Optional[str] = Field(None, min_length=2, max_length=120)
    status: Optional[Status] = None
    salary_lpa: Optional[float] = Field(None, gt=0)
    notes: Optional[str] = Field(None, max_length=500)

    @model_validator(mode="after")
    def no_null_for_required_fields(self):
        # salary_lpa may be cleared with null; the others are NOT NULL columns.
        for field in ("role", "status", "notes"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class ApplicationRead(BaseModel):
    id: int
    company_id: int
    company_name: str
    role: str
    status: Status
    applied_on: date
    salary_lpa: Optional[float]
    notes: str


# ---- Stats ----

class CompanyCount(BaseModel):
    company: str
    applications: int


class StatsRead(BaseModel):
    total: int
    by_status: dict
    per_company: List[CompanyCount]
    avg_offer_lpa: Optional[float]


# ---- AI follow-up ----

class FollowUpRequest(BaseModel):
    application_id: int
    tone: Tone = "formal"


class FollowUpResponse(BaseModel):
    application_id: int
    source: Literal["llm", "template"]
    draft: str
