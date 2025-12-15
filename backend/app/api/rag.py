from fastapi import APIRouter, HTTPException
from app.services.major_repository import MajorRepository
from app.services.rag_service import RagService

router = APIRouter(prefix="/api/rag", tags=["rag"])

repo = MajorRepository()


@router.post("/build")
def build_index(limit: int | None = None, chunk_size: int = 500):
    # 캐시에서 majors 가져오기
    repo.load_cache()
    majors = list(repo._majors.values())  # MVP: 내부 접근 허용(보고서에 추후 개선으로 쓰기 좋음)
    if limit:
        majors = majors[:limit]

    if not majors:
        raise HTTPException(status_code=400, detail="majors cache is empty. ingest first.")

    rag = RagService()
    n = rag.build_docs(majors, chunk_size=chunk_size)
    return {"indexed": n, "chunk_size": chunk_size}


@router.get("/test")
def test_retrieve(q: str):
    rag = RagService()
    hits = rag.retrieve(q, k=5)
    return {"hits": hits}
