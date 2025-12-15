import React, { useState } from "react";
import { chat } from "../api/client";
import ChatBubble from "../components/ChatBubble";
import MajorCard from "../components/MajorCard";
import type { MajorSummary } from "../types/major";

interface Message {
  id: string;
  role: "user" | "ai";
  content: string;
}

function ChatPage() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [suggested, setSuggested] = useState<MajorSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const send = async () => {
    const q = input.trim();
    if (!q || loading) return;
    const userMsg: Message = { id: crypto.randomUUID(), role: "user", content: q };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    setError(null);
    try {
      const res = await chat(q);
      setMessages((prev) => [...prev, { id: crypto.randomUUID(), role: "ai", content: res.answer }]);
      setSuggested(res.suggested_majors || []);
    } catch (err: any) {
      setError(err.message || "응답 실패");
    } finally {
      setLoading(false);
    }
  };

  const handleKey = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      e.preventDefault();
      send();
    }
  };

  return (
    <div className="surface" style={{ padding: 20, display: "flex", flexDirection: "column", gap: 16 }}>
      <div>
        <div className="section-title">챗봇</div>
        <div className="muted">자연어로 질문하면 RAG 기반 추천을 제공합니다.</div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 12, minHeight: 320 }}>
        {messages.length === 0 && <div className="muted">“부산에서 임베디드 관련 학과 추천해줘” 처럼 물어보세요.</div>}
        {messages.map((m) => (
          <ChatBubble key={m.id} role={m.role} content={m.content} />
        ))}
      </div>
      <div style={{ display: "flex", gap: 10 }}>
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder="질문을 입력하세요"
        />
        <button className="button" onClick={send} disabled={loading} style={{ minWidth: 90 }}>
          {loading ? "전송 중" : "전송"}
        </button>
      </div>
      {error && <div style={{ color: "#c0392b" }}>오류: {error}</div>}
      {suggested.length > 0 && (
        <div>
          <div className="section-title">추천 학과</div>
          <div className="card-grid">
            {suggested.map((m) => (
              <MajorCard key={m.id} major={m} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ChatPage;
