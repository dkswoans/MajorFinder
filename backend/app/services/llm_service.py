from langchain_groq import ChatGroq
from app.core.config import settings


class LlmService:
    def __init__(self):
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY가 필요합니다 (.env 확인).")

        self.llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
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
