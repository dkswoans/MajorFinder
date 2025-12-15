"""
공공데이터 호출 모듈
실제 API endpoint는 data.go.kr에서 발급받은 “대학별 학과정보 OpenAPI”의 URL/파라미터에 맞춰 조정해야 한다.
우선은 “형태”를 만들어두고, endpoint/필드명은 쉽게 바꿀 수 있게 분리한다.
"""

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
