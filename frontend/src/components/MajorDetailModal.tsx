import { useEffect, useState } from "react";
import { getMajorDetail } from "../api/client";
import type { MajorDetail } from "../types/major";

interface Props {
  majorId: string | null;
  onClose: () => void;
}

function MajorDetailModal({ majorId, onClose }: Props) {
  const [data, setData] = useState<MajorDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!majorId) return;
    let mounted = true;
    setLoading(true);
    setError(null);
    getMajorDetail(majorId)
      .then((res) => {
        if (mounted) setData(res);
      })
      .catch((err) => {
        if (mounted) setError(err.message || "불러오기 실패");
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [majorId]);

  if (!majorId) return null;

  return (
    <div
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(14, 23, 42, 0.35)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: 16,
        zIndex: 1000,
      }}
      onClick={onClose}
    >
      <div
        className="surface"
        style={{ width: "min(720px, 100%)", padding: 20, position: "relative" }}
        onClick={(e) => e.stopPropagation()}
      >
        <button
          onClick={onClose}
          style={{
            position: "absolute",
            right: 12,
            top: 12,
            border: "none",
            background: "#eef3ff",
            borderRadius: 8,
            padding: "6px 10px",
            cursor: "pointer",
          }}
        >
          닫기
        </button>
        {loading && <div className="muted">불러오는 중...</div>}
        {error && <div className="muted">오류: {error}</div>}
        {data && (
          <div>
            <div style={{ fontSize: 13, color: "#1c5b8a", fontWeight: 700 }}>{data.school_name}</div>
            <div style={{ fontSize: 22, fontWeight: 800, marginBottom: 8 }}>{data.major_name}</div>
            <div className="chips">
              {data.region && <span className="pill">지역: {data.region}</span>}
              {data.field && <span className="pill">계열: {data.field}</span>}
              {data.degree && <span className="pill">학위: {data.degree}</span>}
              {data.years && <span className="pill">연한: {data.years}년</span>}
              {data.day_night && <span className="pill">주야: {data.day_night}</span>}
            </div>
            <div style={{ marginTop: 16 }}>
              <div className="section-title">학과 특성</div>
              <div className="muted" style={{ whiteSpace: "pre-line" }}>{data.features || "정보 없음"}</div>
            </div>
            <div style={{ marginTop: 16 }}>
              <div className="section-title">관련 직업</div>
              {data.related_jobs?.length ? (
                <div className="chips">
                  {data.related_jobs.map((job) => (
                    <span key={job} className="pill">
                      {job}
                    </span>
                  ))}
                </div>
              ) : (
                <div className="muted">정보 없음</div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default MajorDetailModal;
