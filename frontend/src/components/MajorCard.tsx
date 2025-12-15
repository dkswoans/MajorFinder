import type { MajorSummary } from "../types/major";

interface Props {
  major: MajorSummary;
  onClick?: (id: string) => void;
}

function MajorCard({ major, onClick }: Props) {
  return (
    <div
      className="surface"
      style={{ padding: 16, cursor: onClick ? "pointer" : "default" }}
      onClick={() => onClick?.(major.id)}
    >
      <div style={{ fontSize: 14, fontWeight: 700, color: "#1c5b8a" }}>{major.school_name}</div>
      <div style={{ fontSize: 18, fontWeight: 800, marginTop: 4 }}>{major.major_name}</div>
      <div className="chips">
        {major.region && <span className="pill">지역: {major.region}</span>}
        {major.field && <span className="pill">계열: {major.field}</span>}
        {major.degree && <span className="pill">학위: {major.degree}</span>}
        {major.years && <span className="pill">연한: {major.years}년</span>}
      </div>
    </div>
  );
}

export default MajorCard;
