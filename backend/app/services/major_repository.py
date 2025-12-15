import json
import os
import hashlib
import re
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
            if not school:
                school = str(it.get("학교명칭") or "").strip()
            major = str(
                it.get("majorName")
                or it.get("학과명")
                or it.get("학부_과(전공)명")
                or ""
            ).strip()
            if not school or not major:
                continue

            major_id = make_major_id(school, major)
            detail = MajorDetail(
                id=major_id,
                school_name=school,
                major_name=major,
                region=str(it.get("region") or it.get("시도") or it.get("지역") or "").strip() or None,
                field=str(
                    it.get("field")
                    or it.get("계열")
                    or it.get("표준분류대계열")
                    or it.get("대학자체대계열")
                    or ""
                ).strip() or None,
                degree=str(it.get("degree") or it.get("학위") or it.get("학위과정") or "").strip() or None,
                years=_parse_years(it.get("years") or it.get("수업연한")),
                day_night=str(it.get("dayNight") or it.get("주야") or it.get("주야구분") or "").strip() or None,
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


def _parse_years(val: Any) -> int | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    # "4년", "2.5년" 등 숫자 추출
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if not m:
        return None
    num = float(m.group(1))
    return int(num) if num.is_integer() else None
