import { FormEvent, useState } from "react";
import { askQuestion, clearSession, ingestUrl, validateKey } from "./services/api";
import type { ChatMessage, IngestedPage } from "./types";
import "./App.css";

export default function App() {
  const [apiKey, setApiKey] = useState("");
  const [keyValidated, setKeyValidated] = useState(false);
  const [validating, setValidating] = useState(false);

  const [urlInput, setUrlInput] = useState("");
  const [ingesting, setIngesting] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [pages, setPages] = useState<IngestedPage[]>([]);

  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [error, setError] = useState<string | null>(null);

  async function handleValidateKey(event: FormEvent) {
    event.preventDefault();
    if (!apiKey.trim()) return;
    setError(null);
    setValidating(true);
    try {
      await validateKey(apiKey.trim());
      setKeyValidated(true);
    } catch (err) {
      setKeyValidated(false);
      setError(err instanceof Error ? err.message : "Failed to validate API key.");
    } finally {
      setValidating(false);
    }
  }

  async function handleIngest(event: FormEvent) {
    event.preventDefault();
    if (!urlInput.trim() || !keyValidated) return;
    setError(null);
    setIngesting(true);
    try {
      const result = await ingestUrl(urlInput.trim(), apiKey.trim(), sessionId);
      setSessionId(result.session_id);
      setPages((prev) => [
        ...prev,
        { url: result.url, title: result.title, chunksAdded: result.chunks_added },
      ]);
      setUrlInput("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to ingest URL.");
    } finally {
      setIngesting(false);
    }
  }

  async function handleAsk(event: FormEvent) {
    event.preventDefault();
    if (!question.trim() || !sessionId || !keyValidated) return;

    const userText = question.trim();
    setQuestion("");
    setError(null);
    setMessages((prev) => [
      ...prev,
      { id: crypto.randomUUID(), role: "user", content: userText },
    ]);
    setAsking(true);

    try {
      const result = await askQuestion(sessionId, userText, apiKey.trim());
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: result.answer,
          sources: result.sources,
        },
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to answer question.");
    } finally {
      setAsking(false);
    }
  }

  async function handleClear() {
    setError(null);
    if (sessionId) {
      try {
        await clearSession(sessionId);
      } catch {
        // Ignore cleanup errors when resetting local state.
      }
    }
    setSessionId(null);
    setPages([]);
    setMessages([]);
  }

  return (
    <div className="app-shell">
      <header className="header">
        <div className="brand">
          <h1>QueryWeb</h1>
          <p>Scrape any web page and chat with its content using Gemini RAG</p>
        </div>
        <div className={`status-pill ${keyValidated ? "ready" : ""}`}>
          {keyValidated ? "Gemini Key Ready" : "API Key Required"}
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <main className="grid">
        <aside className="sidebar">
          <section className="card">
            <h2 className="section-title">1. Gemini API Key</h2>
            <form className="row" onSubmit={handleValidateKey}>
              <input
                type="password"
                placeholder="AIza..."
                value={apiKey}
                onChange={(e) => {
                  setApiKey(e.target.value);
                  setKeyValidated(false);
                }}
              />
              <button type="submit" disabled={validating || !apiKey.trim()}>
                {validating ? "Checking..." : keyValidated ? "Verified" : "Verify"}
              </button>
            </form>
            <p className="hint">Held in browser memory only; never saved to disk.</p>
          </section>

          <section className="card">
            <h2 className="section-title">2. Index a Web Page</h2>
            <form className="row" onSubmit={handleIngest}>
              <input
                type="url"
                placeholder="https://example.com/article"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
                disabled={!keyValidated || ingesting}
              />
              <button type="submit" disabled={!keyValidated || ingesting || !urlInput.trim()}>
                {ingesting ? "Indexing..." : "Add URL"}
              </button>
            </form>
          </section>

          <section className="card">
            <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
              <h2 className="section-title" style={{ margin: 0 }}>
                Indexed Pages ({pages.length})
              </h2>
              <button
                type="button"
                className="secondary"
                onClick={handleClear}
                disabled={!sessionId && messages.length === 0}
              >
                Reset
              </button>
            </div>
            {pages.length === 0 ? (
              <p className="hint">No pages indexed in this session yet.</p>
            ) : (
              <ul className="page-list" style={{ marginTop: 12 }}>
                {pages.map((page, index) => (
                  <li className="page-item" key={`${page.url}-${index}`}>
                    <div><strong>{page.title}</strong></div>
                    <a href={page.url} target="_blank" rel="noreferrer">
                      {page.url}
                    </a>
                    <div className="hint">{page.chunksAdded} chunks indexed</div>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </aside>

        <section className="card chat-panel">
          <div className="messages">
            {messages.length === 0 ? (
              <div className="empty-state">
                Verify your Gemini API key, add one or more URLs on the left, and ask any question about their content.
              </div>
            ) : (
              messages.map((msg) => (
                <div key={msg.id} className={`message ${msg.role}`}>
                  <div>{msg.content}</div>
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="sources">
                      {msg.sources.map((src, idx) => (
                        <div key={idx} className="source-chip">
                          Source:{" "}
                          <a href={src.url} target="_blank" rel="noreferrer">
                            {src.title}
                          </a>{" "}
                          (score: {src.score})
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          <form className="chat-form" onSubmit={handleAsk}>
            <input
              type="text"
              placeholder={
                pages.length > 0
                  ? "Ask a question about the indexed web pages..."
                  : "Index at least one URL to start chatting..."
              }
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              disabled={!keyValidated || pages.length === 0 || asking}
            />
            <button
              type="submit"
              disabled={!keyValidated || pages.length === 0 || asking || !question.trim()}
            >
              {asking ? "Thinking..." : "Ask"}
            </button>
          </form>
        </section>
      </main>
    </div>
  );
}
