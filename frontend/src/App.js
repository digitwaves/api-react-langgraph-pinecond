import { useState, useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";

function App() {
  const [messages, setMessages] = useState(() => {
    const saved = localStorage.getItem("chat_history");
    return saved ? JSON.parse(saved) : [];
  });

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  // Save chat history
  useEffect(() => {
    localStorage.setItem("chat_history", JSON.stringify(messages));
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Fake streaming effect
  function streamText(text, callback) {
    let index = 0;
    let current = "";

    const interval = setInterval(() => {
      current += text[index];
      index++;

      callback(current);

      if (index >= text.length) {
        clearInterval(interval);
      }
    }, 15); // speed (lower = faster)
  }

  async function sendMessage() {
    if (!input.trim() || loading) return;

    const userMessage = { role: "user", content: input };
    setMessages((prev) => [...prev, userMessage]);

    const question = input;
    setInput("");
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ question })
      });

      const data = await res.json();

      // Add empty assistant message first
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "" }
      ]);

      // Stream into last message
      streamText(data.answer, (partial) => {
        setMessages((prev) => {
          const updated = [...prev];
          updated[updated.length - 1].content = partial;
          return updated;
        });
      });

    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error connecting to API." }
      ]);
    }

    setLoading(false);
  }

  function handleKeyPress(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  }

  function clearChat() {
    localStorage.removeItem("chat_history");
    setMessages([]);
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h1>RAG AI Chat</h1>
        <button onClick={clearChat} style={styles.clearBtn}>
          Clear
        </button>
      </div>

      <div style={styles.chatBox}>
        {messages.map((msg, index) => (
          <div
            key={index}
            style={{
              ...styles.message,
              alignSelf:
                msg.role === "user" ? "flex-end" : "flex-start",
              background:
                msg.role === "user" ? "#6366f1" : "#1f2937",
              color: "#fff"
            }}
          >
            <ReactMarkdown>{msg.content}</ReactMarkdown>
          </div>
        ))}

        {loading && <div style={styles.loading}>Thinking...</div>}
        <div ref={bottomRef} />
      </div>

      <div style={styles.inputArea}>
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyPress}
          placeholder="Ask something..."
          style={styles.input}
          rows={2}
        />

        <button
          onClick={sendMessage}
          style={styles.button}
          disabled={loading}
        >
          {loading ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
}

const styles = {
  container: {
    maxWidth: "800px",
    margin: "0 auto",
    padding: "20px",
    fontFamily: "Arial",
    color: "#fff",
    background: "#111827",
    minHeight: "100vh"
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center"
  },
  clearBtn: {
    background: "#ef4444",
    color: "#fff",
    border: "none",
    padding: "6px 10px",
    borderRadius: "5px",
    cursor: "pointer"
  },
  chatBox: {
    display: "flex",
    flexDirection: "column",
    height: "500px",
    overflowY: "auto",
    border: "1px solid #374151",
    padding: "10px",
    borderRadius: "10px",
    marginBottom: "10px",
    background: "#111827"
  },
  message: {
    padding: "10px",
    margin: "5px 0",
    borderRadius: "10px",
    maxWidth: "75%",
    lineHeight: "1.4"
  },
  inputArea: {
    display: "flex",
    gap: "10px"
  },
  input: {
    flex: 1,
    padding: "10px",
    borderRadius: "5px",
    border: "1px solid #374151",
    background: "#1f2937",
    color: "#fff"
  },
  button: {
    padding: "10px 15px",
    background: "#6366f1",
    color: "#fff",
    border: "none",
    borderRadius: "5px",
    cursor: "pointer"
  },
  loading: {
    fontStyle: "italic",
    color: "#9ca3af"
  }
};

export default App;