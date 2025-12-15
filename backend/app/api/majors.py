from fastapi import APIRouter, HTTPException, Query
from app.services.major_repository import MajorRepository
from app.models.major import MajorSummary, MajorDetail

router = APIRouter(prefix="/api/majors", tags=["majors"])

repo = MajorRepository()


@router.get("/search", response_model=list[MajorSummary])
def search_majors(
    region: str | None = Query(default=None),
    field: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
):
    return repo.search(region=region, field=field, keyword=keyword, limit=limit)


@router.get("/{major_id}", response_model=MajorDetail)
def get_major(major_id: str):
    m = repo.get(major_id)
    if not m:
        raise HTTPException(status_code=404, detail="major not found")
    return m
