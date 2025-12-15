interface Props {
  role: "user" | "ai";
  content: string;
}

function ChatBubble({ role, content }: Props) {
  const isUser = role === "user";
  return (
    <div style={{ display: "flex", justifyContent: isUser ? "flex-end" : "flex-start" }}>
      <div
        className="surface"
        style={{
          maxWidth: "70%",
          padding: 12,
          borderRadius: 14,
          background: isUser ? "linear-gradient(120deg, #1c9fb5, #1b7cc2)" : "#ffffff",
          color: isUser ? "#fff" : "#0e172a",
          whiteSpace: "pre-line",
        }}
      >
        {content}
      </div>
    </div>
  );
}

export default ChatBubble;
