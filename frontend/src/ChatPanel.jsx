import { useEffect, useRef, useState } from "react";
import { askQuestion } from "./api";

export default function ChatPanel({ hasDocuments }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [isThinking, setIsThinking] = useState(false);
  const listRef = useRef(null);

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isThinking]);

  async function handleSubmit(e) {
    e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || isThinking) return;

    const userMessage = { role: "user", text: trimmed };
    setMessages((prev) => [...prev, userMessage]);
    setQuestion("");
    setIsThinking(true);

    try {
      const result = await askQuestion(trimmed);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: result.answer, sources: result.sources },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "Die Frage konnte nicht beantwortet werden. Läuft das Sprachmodell (Ollama)?",
          isError: true,
        },
      ]);
    } finally {
      setIsThinking(false);
    }
  }

  return (
    <section className="panel panel--chat">
      <h2>Fragen</h2>

      <div className="chat-list" ref={listRef}>
        {messages.length === 0 && (
          <p className="chat-list__empty">
            {hasDocuments
              ? "Stell eine Frage zu deinen hochgeladenen Dokumenten."
              : "Lade zuerst ein Dokument hoch, dann kannst du Fragen dazu stellen."}
          </p>
        )}

        {messages.map((m, i) => (
          <div key={i} className={`bubble bubble--${m.role} ${m.isError ? "bubble--error" : ""}`}>
            <p>{m.text}</p>
            {m.sources && m.sources.length > 0 && (
              <details className="sources">
                <summary>Quelle{m.sources.length > 1 ? "n" : ""}</summary>
                {m.sources.map((s, j) => (
                  <p key={j} className="sources__chunk">
                    {s}
                  </p>
                ))}
              </details>
            )}
          </div>
        ))}

        {isThinking && (
          <div className="bubble bubble--assistant bubble--thinking">
            <span className="dot" />
            <span className="dot" />
            <span className="dot" />
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Wie viele Urlaubstage habe ich?"
          disabled={!hasDocuments}
        />
        <button type="submit" disabled={!hasDocuments || isThinking}>
          Fragen
        </button>
      </form>
    </section>
  );
}
