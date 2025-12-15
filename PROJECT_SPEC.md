PROJECT_SPEC.md — MajorFinder (대학 학과 정보 RAG + MCP + FastAPI)
0) 목표

MajorFinder는 공공데이터(대학별 학과정보 OpenAPI)를 활용해 대학/학과 정보를 수집·정규화하고, 이를 **RAG(Vector DB)**로 검색/요약하며, LLM이 MCP Tool을 호출해 자연어 질문에 답하는 웹 API 서비스이다.

필수 조건:

FastAPI ✅

MCP (직접 만든 MCP 서버 또는 MCP Tool) ✅

LangChain / LLM / RAG ✅

선택:

React 프론트엔드(옵션)

공공데이터포털(data.go.kr) API 활용(사용)

1) 기능 요구사항 (MVP)
1.1 학과 검색 REST API

지역(region), 계열(field), 키워드(keyword)로 학과 목록을 검색한다.

결과는 정규화된 스키마로 반환한다.

엔드포인트:

GET /api/majors/search?region=부산&field=공학&keyword=소프트웨어

1.2 학과 상세 REST API

major_id로 특정 학과의 상세 정보를 조회한다.

엔드포인트:

GET /api/majors/{major_id}

1.3 RAG 인덱싱

공공데이터 API로 가져온 학과 데이터(학교명/학과명/계열/특성/관련직업 등)를 문서화하여 벡터DB에 저장한다.

서버 실행 중 인덱스가 없으면 POST /api/rag/build로 인덱스 생성 가능.

1.4 챗봇 API

사용자의 자연어 질문을 입력받아:

(필요 시) MCP tool로 학과 검색

후보 학과를 RAG로 보강(특성/관련직업 등 근거)

LLM이 “추천/근거/주의사항” 형태로 답변 생성

엔드포인트:

POST /api/chat

1.5 MCP 서버

LLM이 호출할 수 있는 MCP tool 2개 제공:

search_majors(region, field, keyword, limit)

get_major_detail(major_id)

2) 기술 스택

Backend: Python 3.12, FastAPI, Uvicorn

LLM/RAG: LangChain, OpenAI(or 호환 LLM), ChromaDB

HTTP: httpx

Config: python-dotenv

MCP: mcp Python SDK (Model Context Protocol)

Optional Frontend: React + Vite

3) 환경 변수 (.env)

프로젝트 루트에 .env 파일 생성:

# 공공데이터포털 API 키 (인코딩된 서비스키 그대로)
DATA_GO_KR_SERVICE_KEY=PUT_YOUR_DATA_GO_KR_KEY_HERE

# OpenAI (또는 호환 LLM) 키
OPENAI_API_KEY=PUT_YOUR_OPENAI_KEY_HERE
OPENAI_MODEL=gpt-4o-mini

# Groq (LLM)
GROQ_API_KEY=PUT_YOUR_GROQ_KEY_HERE
GROQ_MODEL=llama-3.1-8b-instant

# Embedding
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# RAG 저장 경로
CHROMA_PERSIST_DIR=./backend/storage/chroma

# FastAPI
APP_HOST=0.0.0.0
APP_PORT=8000

# MCP 서버 포트
MCP_HOST=0.0.0.0
MCP_PORT=8765

4) 폴더 구조 (생성해야 함)

아래 구조로 생성:

majorfinder/
  backend/
    app/
      main.py
      core/
        config.py
      models/
        major.py
      services/
        data_provider.py
        major_repository.py
        rag_service.py
        llm_service.py
      api/
        majors.py
        rag.py
        chat.py
      mcp_server/
        server.py
    requirements.txt
    Dockerfile
  frontend/   # 옵션
  README.md
  PROJECT_SPEC.md
  .env.example

5) 백엔드 구현 지시 (파일별 코드)
5.1 backend/requirements.txt
fastapi==0.115.6
uvicorn[standard]==0.32.1
pydantic==2.10.3
pydantic-settings==2.6.1
python-dotenv==1.0.1
httpx==0.27.2

langchain==0.3.12
langchain-openai==0.2.12
langchain-community==0.3.12
chromadb==0.5.23

mcp==1.1.3

5.2 backend/app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    data_go_kr_service_key: str
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    chroma_persist_dir: str = "./backend/storage/chroma"

    app_host: str = "0.0.0.0"
    app_port: int = 8000

    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8765


settings = Settings()

5.3 backend/app/models/major.py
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

5.4 backend/app/services/data_provider.py

공공데이터 호출 모듈
실제 API endpoint는 data.go.kr에서 발급받은 “대학별 학과정보 OpenAPI”의 URL/파라미터에 맞춰 조정해야 한다.
우선은 “형태”를 만들어두고, endpoint/필드명은 쉽게 바꿀 수 있게 분리한다.

import httpx
from app.core.config import settings


class DataGoKrProvider:
    """
    data.go.kr OpenAPI 호출 래퍼.
    - serviceKey, pageNo, numOfRows, returnType(json) 형태를 가정.
    - 실제 API의 base_url/params는 발급받은 API 문서에 맞게 수정.
    """

    def __init__(self):
        self.service_key = settings.data_go_kr_service_key
        # TODO: 아래 base_url을 발급받은 API의 실제 URL로 변경
        self.base_url = "https://api.data.go.kr/XXXXX/majors"  # PLACEHOLDER

    async def fetch_majors(self, page_no: int = 1, num_rows: int = 100) -> dict:
        params = {
            "serviceKey": self.service_key,
            "pageNo": page_no,
            "numOfRows": num_rows,
            "returnType": "json",
        }
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(self.base_url, params=params)
            r.raise_for_status()
            return r.json()

5.5 backend/app/services/major_repository.py

공공데이터 원본(JSON)을 받아 “정규화”하고, 내부 major_id를 만든다.
MVP는 DB 없이 “메모리 + 캐시(json 파일)”로 저장한다.

import json
import os
import hashlib
from typing import Any

from app.models.major import MajorSummary, MajorDetail


CACHE_PATH = "./backend/storage/majors_cache.json"


def _ensure_storage_dir():
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)


def make_major_id(school: str, major: str) -> str:
    raw = f"{school}::{major}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


class MajorRepository:
    def __init__(self):
        _ensure_storage_dir()
        self._majors: dict[str, MajorDetail] = {}
        self._loaded = False

    def load_cache(self) -> None:
        if self._loaded:
            return
        if os.path.exists(CACHE_PATH):
            with open(CACHE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            for item in data:
                m = MajorDetail(**item)
                self._majors[m.id] = m
        self._loaded = True

    def save_cache(self) -> None:
        _ensure_storage_dir()
        data = [m.model_dump() for m in self._majors.values()]
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def upsert_from_raw_items(self, raw_items: list[dict[str, Any]]) -> int:
        """
        raw_items는 data.go.kr 응답에서 item 리스트라고 가정.
        실제 필드명은 API 문서에 맞춰 map 수정 필요.
        """
        self.load_cache()
        count = 0
        for it in raw_items:
            # TODO: 실제 필드명으로 바꾸기
            school = str(it.get("schoolName") or it.get("학교명") or "").strip()
            major = str(it.get("majorName") or it.get("학과명") or "").strip()
            if not school or not major:
                continue

            major_id = make_major_id(school, major)
            detail = MajorDetail(
                id=major_id,
                school_name=school,
                major_name=major,
                region=str(it.get("region") or it.get("시도") or "").strip() or None,
                field=str(it.get("field") or it.get("계열") or "").strip() or None,
                degree=str(it.get("degree") or it.get("학위") or "").strip() or None,
                years=int(it.get("years") or it.get("수업연한") or 0) or None,
                day_night=str(it.get("dayNight") or it.get("주야") or "").strip() or None,
                features=str(it.get("features") or it.get("학과특성") or "").strip() or None,
                related_jobs=_parse_jobs(it),
                raw_source=it,
            )
            self._majors[major_id] = detail
            count += 1

        self.save_cache()
        return count

    def search(self, region: str | None, field: str | None, keyword: str | None, limit: int = 50) -> list[MajorSummary]:
        self.load_cache()
        items = list(self._majors.values())

        def ok(m: MajorDetail) -> bool:
            if region and (not m.region or region not in m.region):
                return False
            if field and (not m.field or field not in m.field):
                return False
            if keyword:
                k = keyword.lower()
                blob = f"{m.school_name} {m.major_name} {m.features or ''} {' '.join(m.related_jobs)}".lower()
                if k not in blob:
                    return False
            return True

        out: list[MajorSummary] = []
        for m in items:
            if ok(m):
                out.append(MajorSummary(**m.model_dump()))
            if len(out) >= limit:
                break
        return out

    def get(self, major_id: str) -> MajorDetail | None:
        self.load_cache()
        return self._majors.get(major_id)


def _parse_jobs(it: dict[str, Any]) -> list[str]:
    # TODO: 실제 API 필드명에 맞춰 수정
    jobs = it.get("relatedJobs") or it.get("관련직업") or []
    if isinstance(jobs, list):
        return [str(x).strip() for x in jobs if str(x).strip()]
    if isinstance(jobs, str):
        # "직업1,직업2" 형태 가정
        return [x.strip() for x in jobs.split(",") if x.strip()]
    return []

5.6 backend/app/services/rag_service.py

ChromaDB에 학과 문서를 인덱싱하고 검색하는 서비스

import os
from app.core.config import settings
from app.models.major import MajorDetail
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings


COLLECTION = "majors"


class RagService:
    def __init__(self):
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY가 필요합니다 (.env 확인).")

        self.emb = OpenAIEmbeddings(api_key=settings.openai_api_key)
        self.vdb = Chroma(
            collection_name=COLLECTION,
            embedding_function=self.emb,
            persist_directory=settings.chroma_persist_dir,
        )

    def build_docs(self, majors: list[MajorDetail]) -> int:
        """
        majors를 RAG 문서로 만들어 저장.
        """
        texts = []
        metadatas = []
        ids = []

        for m in majors:
            doc = self._major_to_doc(m)
            texts.append(doc)
            metadatas.append({
                "major_id": m.id,
                "school_name": m.school_name,
                "major_name": m.major_name,
                "region": m.region or "",
                "field": m.field or "",
            })
            ids.append(m.id)

        # upsert 형태: Chroma는 add_texts로 id 중복이면 에러 나는 경우가 있어
        # 기존 컬렉션을 지우지 않고 갈 거면, 안전하게 delete 후 add 하도록 처리
        # MVP: 같은 id 있으면 delete 후 add
        existing = set(self.vdb.get(include=[]).get("ids", []))
        to_delete = [i for i in ids if i in existing]
        if to_delete:
            self.vdb.delete(ids=to_delete)

        self.vdb.add_texts(texts=texts, metadatas=metadatas, ids=ids)
        self.vdb.persist()
        return len(ids)

    def retrieve(self, query: str, k: int = 5) -> list[dict]:
        docs = self.vdb.similarity_search(query, k=k)
        out = []
        for d in docs:
            out.append({
                "page_content": d.page_content,
                "metadata": d.metadata,
            })
        return out

    def _major_to_doc(self, m: MajorDetail) -> str:
        jobs = ", ".join(m.related_jobs) if m.related_jobs else "정보 없음"
        return (
            f"학교: {m.school_name}\n"
            f"학과: {m.major_name}\n"
            f"지역: {m.region or '정보 없음'}\n"
            f"계열: {m.field or '정보 없음'}\n"
            f"학위/연한: {m.degree or '정보 없음'} / {m.years or '정보 없음'}\n"
            f"주야: {m.day_night or '정보 없음'}\n"
            f"학과특성: {m.features or '정보 없음'}\n"
            f"관련직업: {jobs}\n"
        )

5.7 backend/app/services/llm_service.py

LLM 호출 + 답변 포맷
“추천 3~5개 + 근거 + 다음 질문 제안” 형태로 구성.

from langchain_openai import ChatOpenAI
from app.core.config import settings


class LlmService:
    def __init__(self):
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY가 필요합니다 (.env 확인).")

        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.2,
        )

    async def answer(self, question: str, candidates: list[dict], rag_snippets: list[dict]) -> str:
        """
        candidates: REST/MCP로 얻은 후보 학과 요약 리스트(dict)
        rag_snippets: RAG 검색 결과
        """
        prompt = self._make_prompt(question, candidates, rag_snippets)
        msg = await self.llm.ainvoke(prompt)
        return str(msg.content)

    def _make_prompt(self, question: str, candidates: list[dict], rag_snippets: list[dict]) -> str:
        cand_text = "\n".join(
            [f"- ({c.get('id')}) {c.get('school_name')} / {c.get('major_name')} / {c.get('region')} / {c.get('field')}"
             for c in candidates[:8]]
        ) or "- 후보 없음"

        rag_text = "\n\n".join(
            [f"[{i+1}] major_id={r.get('metadata', {}).get('major_id')}\n{r.get('page_content')}"
             for i, r in enumerate(rag_snippets[:6])]
        ) or "RAG 근거 없음"

        return f"""
너는 고등학생의 진로 상담을 돕는 '대학 학과 추천 도우미'다.
사용자 질문에 대해 아래 후보/근거를 바탕으로 추천을 제시하라.

[사용자 질문]
{question}

[후보 학과 목록(필터 검색 결과)]
{cand_text}

[RAG 근거(학과 설명 문서)]
{rag_text}

[출력 규칙]
- 한국어로 작성
- 추천 학과는 3~5개 (후보가 적으면 가능한 만큼)
- 각 학과마다: "학교/학과", "왜 추천인지(근거 2개)", "어울리는 성향/관심"
- 마지막에 "추가로 물어볼 질문 2개" 제안
- 모르면 모른다고 하고, 대신 확인할 방법을 안내
""".strip()

6) API 라우터
6.1 backend/app/api/majors.py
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

6.2 backend/app/api/rag.py

캐시 로드 → RAG 빌드, 그리고 RAG 검색 테스트

from fastapi import APIRouter, HTTPException
from app.services.major_repository import MajorRepository
from app.services.rag_service import RagService

router = APIRouter(prefix="/api/rag", tags=["rag"])

repo = MajorRepository()


@router.post("/build")
def build_index():
    # 캐시에서 majors 가져오기
    repo.load_cache()
    majors = list(repo._majors.values())  # MVP: 내부 접근 허용(보고서에 추후 개선으로 쓰기 좋음)

    if not majors:
        raise HTTPException(status_code=400, detail="majors cache is empty. ingest first.")

    rag = RagService()
    n = rag.build_docs(majors)
    return {"indexed": n}


@router.get("/test")
def test_retrieve(q: str):
    rag = RagService()
    hits = rag.retrieve(q, k=5)
    return {"hits": hits}

6.3 backend/app/api/chat.py

질문 → 1) 필터 검색으로 후보 학과 찾기 → 2) RAG로 근거 보강 → 3) LLM 답변 생성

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

7) 데이터 수집(ingest) 엔드포인트
7.1 backend/app/api/ingest.py (추가 생성)

공공데이터 API 호출 → raw items 추출 → repo에 저장

from fastapi import APIRouter, HTTPException
from app.services.data_provider import DataGoKrProvider
from app.services.major_repository import MajorRepository

router = APIRouter(prefix="/api", tags=["ingest"])

provider = DataGoKrProvider()
repo = MajorRepository()


@router.post("/ingest")
async def ingest(page_no: int = 1, num_rows: int = 200):
    try:
        payload = await provider.fetch_majors(page_no=page_no, num_rows=num_rows)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"data.go.kr fetch failed: {e}")

    # TODO: 실제 응답 구조에 맞춰 items 추출
    items = _extract_items(payload)
    if not items:
        raise HTTPException(status_code=400, detail="no items extracted (check response mapping)")

    n = repo.upsert_from_raw_items(items)
    return {"upserted": n}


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

8) FastAPI 엔트리포인트
8.1 backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.majors import router as majors_router
from app.api.rag import router as rag_router
from app.api.chat import router as chat_router
from app.api.ingest import router as ingest_router

app = FastAPI(title="MajorFinder", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(majors_router)
app.include_router(rag_router)
app.include_router(chat_router)
app.include_router(ingest_router)


@app.get("/health")
def health():
    return {"ok": True}

9) MCP 서버 구현
9.1 backend/app/mcp_server/server.py
import asyncio
from mcp.server.fastmcp import FastMCP

from app.services.major_repository import MajorRepository

mcp = FastMCP("majorfinder-mcp")
repo = MajorRepository()


@mcp.tool()
def search_majors(region: str | None = None, field: str | None = None, keyword: str | None = None, limit: int = 20):
    """
    지역/계열/키워드로 학과를 검색한다.
    """
    results = repo.search(region=region, field=field, keyword=keyword, limit=limit)
    return [r.model_dump() for r in results]


@mcp.tool()
def get_major_detail(major_id: str):
    """
    major_id로 학과 상세 정보를 조회한다.
    """
    m = repo.get(major_id)
    if not m:
        return {"error": "major not found", "major_id": major_id}
    return m.model_dump()


if __name__ == "__main__":
    # stdio 대신 TCP/HTTP transport는 환경에 따라 다를 수 있음.
    # MVP: stdio 실행을 기본으로 두고, Cursor/Codex에서 MCP로 붙이는 방식 사용
    mcp.run()

MCP 연결은 툴/에이전트 환경마다 설정 방식이 다르니, 일단 stdio MCP로 제공한다.
(보고서에 “MCP server via stdio tool”로 적기 좋음)

10) Dockerfile
10.1 backend/Dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY app /app/app
COPY ../.env /app/.env

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

11) 실행 방법
11.1 로컬 실행
cd majorfinder/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# mac/linux: source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000

11.2 데이터 ingest → 인덱스 빌드 → 테스트

ingest (API 응답 매핑이 맞아야 데이터 쌓임)

curl -X POST "http://localhost:8000/api/ingest?page_no=1&num_rows=200"


RAG 인덱스 빌드

curl -X POST "http://localhost:8000/api/rag/build"


검색 테스트

curl "http://localhost:8000/api/majors/search?keyword=임베디드&limit=10"


챗 테스트

curl -X POST "http://localhost:8000/api/chat" -H "Content-Type: application/json" -d "{\"question\":\"부산에서 임베디드 관련 학과 추천해줘\"}"

11.3 MCP 서버 실행(stdio)
cd majorfinder/backend
python -m app.mcp_server.server

12) (옵션) React 프론트엔드 최소 요구
12.1 화면 구성

/ 검색 페이지: region/field/keyword 입력 → /api/majors/search 호출 → 리스트 출력

/chat 챗 페이지: 질문 입력 → /api/chat 호출 → 답변 + suggested majors 표시

12.2 실행(예시)

Vite로 생성 후 fetch("http://localhost:8000/api/...") 호출

CORS는 백엔드에서 허용되어 있음

13) Trouble Shooting 포인트(보고서용 소재)

공공데이터 API 응답 구조/필드명 매핑

_extract_items() 및 upsert_from_raw_items()에서 실제 키로 수정 필요

RAG 인덱스 품질

문서 구성(학과특성/관련직업/지역/계열)이 검색 품질에 큰 영향

키워드 검색 vs 벡터 검색 혼합(향후 개선)

LLM 환각 방지

“RAG 근거 기반으로만 말하기” 프롬프트 규칙 추가

결과가 없을 때는 “확인 필요”로 답변하도록 제한

14) 완료 기준 체크리스트

 /health OK

 /api/ingest 성공 → backend/storage/majors_cache.json 생성

 /api/rag/build 성공 → backend/storage/chroma 생성

 /api/majors/search 결과 출력

 /api/chat 답변 생성 + 추천 학과 리스트 반환

 python -m app.mcp_server.server 실행 가능, tool 2개 동작

15) 다음 개선(최종 제출 “향후 계획”용)

SQLite 도입(정규화 테이블 + 인덱스)로 검색 성능 개선

질문에서 region/field를 LLM 또는 규칙기반으로 추출해 정확도 개선

“학교 홈페이지/주소” 데이터 결합(표준데이터)로 상세정보 강화

결과 페이지에 필터/정렬(4년제 우선, 국립 우선 등) 기능 추가

RAG 근거를 UI에 “출처 카드(학과 문서)”로 함께 표시

16) 매우 중요: data.go.kr API URL/필드 매핑 작업

이 프로젝트에서 유일하게 반드시 손봐야 하는 부분은 아래 2곳이다.

backend/app/services/data_provider.py의 self.base_url
→ 발급받은 “대학별 학과정보 OpenAPI”의 실제 URL로 변경

backend/app/services/major_repository.py의 키 매핑
→ schoolName/majorName/features/relatedJobs 같은 키를
실제 API 응답 키로 교체

이 두 개만 맞추면 나머지는 그대로 돌아가게 설계되어 있다.

위 설명을 토대로 작동가능한 프로젝트 만들어
