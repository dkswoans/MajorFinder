import os
from app.core.config import settings
from app.models.major import MajorDetail
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings


COLLECTION = "majors"


class RagService:
    def __init__(self):
        os.makedirs(settings.chroma_persist_dir, exist_ok=True)
        self.emb = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        self.vdb = Chroma(
            collection_name=COLLECTION,
            embedding_function=self.emb,
            persist_directory=settings.chroma_persist_dir,
        )

    def build_docs(self, majors: list[MajorDetail], chunk_size: int = 500) -> int:
        """
        majors를 RAG 문서로 만들어 저장.
        chunk_size로 나눠서 임베딩/저장하여 메모리 사용을 줄인다.
        """
        ids_all = [m.id for m in majors]

        # upsert: 기존 id 삭제 후 추가
        existing = set(self.vdb.get(include=[]).get("ids", []))
        to_delete = [i for i in ids_all if i in existing]
        if to_delete:
            self.vdb.delete(ids=to_delete)

        total = 0
        for i in range(0, len(majors), chunk_size):
            chunk = majors[i:i + chunk_size]
            texts = []
            metadatas = []
            ids = []
            for m in chunk:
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
            self.vdb.add_texts(texts=texts, metadatas=metadatas, ids=ids)
            total += len(ids)

        self.vdb.persist()
        return total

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
