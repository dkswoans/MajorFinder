import { Link, useLocation } from "react-router-dom";

function Header() {
  const { pathname } = useLocation();
  return (
    <header className="surface" style={{ padding: "16px 20px", marginBottom: 18, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
        <div style={{ width: 38, height: 38, borderRadius: 12, background: "linear-gradient(135deg, #1b7cc2, #1c9fb5)", display: "grid", placeItems: "center", color: "#fff", fontWeight: 800 }}>M</div>
        <div>
          <div style={{ fontWeight: 800, fontSize: 16 }}>MajorFinder</div>
          <div className="muted" style={{ fontSize: 12 }}>대학 학과 RAG + MCP</div>
        </div>
      </div>
      <nav style={{ display: "flex", gap: 12 }}>
        <Link
          to="/"
          className="button"
          style={{
            background: pathname === "/" ? "linear-gradient(120deg, #1c9fb5, #1b7cc2)" : "#e9f3ff",
            color: pathname === "/" ? "#fff" : "#1c5b8a",
            boxShadow: pathname === "/" ? "0 10px 24px rgba(27, 124, 194, 0.18)" : "none",
          }}
        >
          학과 검색
        </Link>
        <Link
          to="/chat"
          className="button"
          style={{
            background: pathname === "/chat" ? "linear-gradient(120deg, #1c9fb5, #1b7cc2)" : "#e9f3ff",
            color: pathname === "/chat" ? "#fff" : "#1c5b8a",
            boxShadow: pathname === "/chat" ? "0 10px 24px rgba(27, 124, 194, 0.18)" : "none",
          }}
        >
          챗봇
        </Link>
      </nav>
    </header>
  );
}

export default Header;
