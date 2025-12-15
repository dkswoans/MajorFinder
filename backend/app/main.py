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
