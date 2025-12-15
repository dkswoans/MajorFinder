# MajorFinder

대학 학과 정보 RAG + MCP + FastAPI 백엔드 MVP.

## 필수 수정 포인트
- `backend/app/services/data_provider.py`의 `self.base_url`을 발급받은 data.go.kr “대학별 학과정보 OpenAPI” 실제 URL로 교체 (CSV ingest를 쓰면 생략 가능)
- `backend/app/services/major_repository.py`의 필드 매핑을 실제 응답 키로 교체 (현재 CSV 컬럼 `학부_과(전공)명`, `지역`, `표준분류대계열` 등 지원)
- 필요 시 `backend/app/api/ingest.py`의 `_extract_items` 경로를 응답 구조에 맞게 조정

## 로컬 실행
```bash
cd majorfinder/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# mac/linux: source .venv/bin/activate
pip install -r requirements.txt

# .env는 루트(majorfinder/.env) 또는 backend/.env에 준비
uvicorn app.main:app --reload --port 8000
```

## 주요 엔드포인트
- `GET /health`
- `POST /api/ingest?csv_path=...` : CSV 수집 후 캐시 저장 (`backend/storage/majors_cache.json`)
- `POST /api/ingest?page_no=1&num_rows=200` : 공공데이터 수집 (API 키/URL 매핑 필요)
- `POST /api/rag/build` : 캐시된 학과를 벡터 인덱스로 저장 (`backend/storage/chroma`)
- `GET /api/majors/search?region=&field=&keyword=&limit=`
- `GET /api/majors/{major_id}`
- `POST /api/chat` : 질문 → 후보 검색 → RAG 근거 → LLM 답변

## MCP 서버 (stdio)
```bash
cd majorfinder/backend
python -m app.mcp_server.server
```
- 툴: `search_majors(region, field, keyword, limit)`, `get_major_detail(major_id)`

## Docker
```bash
cd majorfinder/backend
docker build -t majorfinder .
docker run -p 8000:8000 --env-file ../.env majorfinder
```

## LLM/RAG
- LLM: ChatGroq (`GROQ_API_KEY`, `GROQ_MODEL`, 기본: `llama-3.1-8b-instant`)
- Embedding: HuggingFace `sentence-transformers/all-MiniLM-L6-v2` (로컬/무료)
