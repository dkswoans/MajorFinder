from pydantic import BaseModel, Field
from typing import Any


class MajorSummary(BaseModel):
    id: str = Field(..., description="내부 major_id")
    school_name: str
    major_name: str
    region: str | None = None
    field: str | None = None
    degree: str | None = None
    years: int | None = None
    day_night: str | None = None


class MajorDetail(MajorSummary):
    features: str | None = None
    related_jobs: list[str] = Field(default_factory=list)
    raw_source: dict[str, Any] | None = None


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    suggested_majors: list[MajorSummary] = Field(default_factory=list)
