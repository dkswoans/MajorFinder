from fastapi import APIRouter
from app.models.major import ChatRequest, ChatResponse, MajorSummary
from app.services.major_repository import MajorRepository
from app.services.rag_service import RagService
from app.services.llm_service import LlmService

router = APIRouter(prefix="/api", tags=["chat"])
repo = MajorRepository()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    question = req.question.strip()

    # (단순 MVP) 질문에서 region/field를 완벽히 파싱하지 않고,
    # keyword만으로 wide 검색 → top 후보를 뽑는다.
    candidates = repo.search(region=None, field=None, keyword=question, limit=10)

    # RAG 검색
    rag = RagService()
    rag_hits = rag.retrieve(question, k=5)

    llm = LlmService()
    answer = await llm.answer(
        question=question,
        candidates=[c.model_dump() for c in candidates],
        rag_snippets=rag_hits,
    )

    suggested = [MajorSummary(**c.model_dump()) for c in candidates[:5]]
    return ChatResponse(answer=answer, suggested_majors=suggested)
