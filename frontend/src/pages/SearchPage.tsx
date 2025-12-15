import { useEffect, useState } from "react";
import { searchMajors } from "../api/client";
import MajorCard from "../components/MajorCard";
import MajorDetailModal from "../components/MajorDetailModal";
import type { MajorSummary } from "../types/major";

const regions = ["", "서울", "부산", "대전", "대구", "광주", "인천", "울산", "경기", "강원", "충북", "충남", "경북", "경남", "전북", "전남", "제주"];
const fields = ["", "공학", "자연", "인문", "사회", "예체능", "의약"];

function SearchPage() {
  const [region, setRegion] = useState("");
  const [field, setField] = useState("");
  const [keyword, setKeyword] = useState("");
  const [results, setResults] = useState<MajorSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const runSearch = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await searchMajors({
        region: region || undefined,
        field: field || undefined,
        keyword: keyword || undefined,
      });
      setResults(data);
    } catch (err: any) {
      setError(err.message || "검색 실패");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runSearch();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="surface" style={{ padding: 20 }}>
      <div className="section-title">학과 검색</div>
      <div className="muted" style={{ marginBottom: 16 }}>지역/계열/키워드를 입력하고 검색하세요.</div>
      <div className="flex gap-12" style={{ flexWrap: "wrap" }}>
        <div style={{ flex: 1, minWidth: 160 }}>
          <label className="muted">지역</label>
          <select className="select" value={region} onChange={(e) => setRegion(e.target.value)}>
            {regions.map((r) => (
              <option key={r || "all"} value={r}>
                {r || "전체"}
              </option>
            ))}
          </select>
        </div>
        <div style={{ flex: 1, minWidth: 160 }}>
          <label className="muted">계열</label>
          <select className="select" value={field} onChange={(e) => setField(e.target.value)}>
            {fields.map((f) => (
              <option key={f || "all"} value={f}>
                {f || "전체"}
              </option>
            ))}
          </select>
        </div>
        <div style={{ flex: 2, minWidth: 200 }}>
          <label className="muted">키워드</label>
          <input className="input" value={keyword} onChange={(e) => setKeyword(e.target.value)} placeholder="예: 소프트웨어, 임베디드, AI" />
        </div>
        <div style={{ display: "flex", alignItems: "flex-end" }}>
          <button className="button" onClick={runSearch} disabled={loading} style={{ minWidth: 100 }}>
            {loading ? "검색 중..." : "검색"}
          </button>
        </div>
      </div>

      {error && <div style={{ color: "#c0392b", marginTop: 12 }}>오류: {error}</div>}
      <div style={{ marginTop: 20 }}>
        <div className="section-title" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span>검색 결과</span>
          <span className="muted">{results.length}건</span>
        </div>
        {loading ? (
          <div className="muted">불러오는 중...</div>
        ) : results.length ? (
          <div className="card-grid">
            {results.map((m) => (
              <MajorCard key={m.id} major={m} onClick={setSelectedId} />
            ))}
          </div>
        ) : (
          <div className="muted">검색 결과가 없습니다.</div>
        )}
      </div>

      <MajorDetailModal majorId={selectedId} onClose={() => setSelectedId(null)} />
    </div>
  );
}

export default SearchPage;
