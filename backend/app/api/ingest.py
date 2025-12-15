import csv
from pathlib import Path

from fastapi import APIRouter, HTTPException
from app.services.data_provider import DataGoKrProvider
from app.services.major_repository import MajorRepository

router = APIRouter(prefix="/api", tags=["ingest"])

provider = DataGoKrProvider()
repo = MajorRepository()


@router.post("/ingest")
async def ingest(page_no: int = 1, num_rows: int = 200, csv_path: str | None = None):
    # CSV 경로가 주어지면 파일로 ingest
    if csv_path:
        path = Path(csv_path)
        if not path.exists():
            raise HTTPException(status_code=400, detail=f"csv not found: {path}")
        try:
            items = _load_csv(path)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"csv parse failed: {e}")
        if not items:
            raise HTTPException(status_code=400, detail="no rows parsed from csv")
        n = repo.upsert_from_raw_items(items)
        return {"source": "csv", "path": str(path), "rows": len(items), "upserted": n}

    # 기본: data.go.kr API 호출
    try:
        payload = await provider.fetch_majors(page_no=page_no, num_rows=num_rows)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"data.go.kr fetch failed: {e}")

    # TODO: 실제 응답 구조에 맞춰 items 추출
    items = _extract_items(payload)
    if not items:
        raise HTTPException(status_code=400, detail="no items extracted (check response mapping)")

    n = repo.upsert_from_raw_items(items)
    return {"source": "api", "upserted": n}


def _extract_items(payload: dict) -> list[dict]:
    """
    응답 구조가 보통 response->body->items->item 형태일 수 있음.
    실제 API 문서 보고 맞게 수정.
    """
    for path in [
        ("response", "body", "items", "item"),
        ("items",),
        ("data",),
    ]:
        cur = payload
        ok = True
        for p in path:
            if isinstance(cur, dict) and p in cur:
                cur = cur[p]
            else:
                ok = False
                break
        if ok and isinstance(cur, list):
            return cur
    return []


def _load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]
