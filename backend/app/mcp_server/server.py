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
