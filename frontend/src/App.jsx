
import { useState, useEffect } from "react";
import "./App.css";
import KnowledgeSearchPage from "./KnowledgeSearchPage";
import SystemMonitorPage from "./SystemMonitorPage";
import SettingsPage from "./SettingsPage";
import AuditLogsPage from "./AuditLogsPage";

const navigation = [
  {
    section: "WORKSPACE",
    items: [
      { id: "overview", label: "Overview", icon: "⌂" },
      { id: "assistant", label: "AI Assistant", icon: "✳" },
      { id: "documents", label: "Documents", icon: "▤" },
      { id: "powerpoint", label: "AI File Generator", icon: "▧" },
      { id: "search", label: "Knowledge Search", icon: "⌕" },
    ],
  },
  {
    section: "PRODUCTIVITY",
    items: [
      { id: "tools", label: "AI Tools", icon: "⚒" },
      { id: "generators", label: "File Generators", icon: "▧" },
    ],
  },
  {
    section: "SYSTEM",
    items: [
      { id: "monitor", label: "System Monitor", icon: "◉" },
      { id: "settings", label: "Settings", icon: "⚙" },
      { id: "audit", label: "Audit Logs", icon: "▤" },
    ],
  },
];

const pageTitles = {
  overview: "Overview",
  assistant: "AI Assistant",
  documents: "Documents",
  powerpoint: "AI File Generator",
  search: "Knowledge Search",
  tools: "AI Tools",
  generators: "File Generators",
  monitor: "System Monitor",
  settings: "Settings",
  audit: "Audit Logs",
};

function App() {
  const [activePage, setActivePage] = useState("overview");

  const navigate = (page) => setActivePage(page);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">S</div>

          <div className="brand-text">
            <h1>SovereignAI</h1>
            <span>PRIVATE AI WORKSPACE</span>
          </div>
        </div>

        <button
          className="new-chat-button"
          onClick={() => navigate("assistant")}
        >
          <span>＋</span>
          New conversation
          <span className="shortcut">⌘ K</span>
        </button>

        <nav className="navigation">
          {navigation.map((group) => (
            <div className="nav-group" key={group.section}>
              <p className="nav-heading">{group.section}</p>

              {group.items.map((item) => (
                <button
                  key={item.id}
                  className={`nav-item ${
                    activePage === item.id ? "active" : ""
                  }`}
                  onClick={() => navigate(item.id)}
                >
                  <span className="nav-icon">{item.icon}</span>
                  <span>{item.label}</span>
                </button>
              ))}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="privacy-card">
            <div className="privacy-icon">◈</div>

            <div>
              <p>Private by design</p>
              <span>Your AI runs locally</span>
            </div>

            <span className="status-dot" />
          </div>

          <div className="user-profile">
            <div className="avatar">H</div>

            <div className="user-details">
              <p>Workspace User</p>
              <span>Local workspace</span>
            </div>

            <button className="profile-menu">···</button>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs">
            <span>Workspace</span>
            <span className="breadcrumb-divider">/</span>
            <strong>{pageTitles[activePage]}</strong>
          </div>

          <div className="topbar-right">
            <div className="connection-status">
              <span className="status-dot" />
              Local environment
            </div>

            <button className="icon-button" title="Notifications">
              ♧
            </button>

            <div className="top-avatar">H</div>
          </div>
        </header>

        <div className="page-content">
          {activePage === "overview" ? (
            <Overview onNavigate={navigate} />
          ) : activePage === "assistant" ? (
            <AssistantPage />
          ) : activePage === "documents" ? (
            <DocumentsPage />
          ) : (activePage === "powerpoint" || activePage === "generators") ? (
            <PowerPointGeneratorPage />
          ) : activePage === "search" ? (
            <KnowledgeSearchPage />
          ) : activePage === "tools" ? (
            <AIToolsPage />
          )
          : activePage === "monitor" ? (
            <SystemMonitorPage />
          )
          : activePage === "settings" ? (
            <SettingsPage />
          )
          : activePage === "audit" ? (
            <AuditLogsPage />
          ) : (
            <PlaceholderPage
              page={activePage}
              onNavigate={navigate}
            />
          )}
        </div>
      </main>
    </div>
  );
}

/* ================================
   OVERVIEW DASHBOARD
================================ */

function Overview({ onNavigate }) {
  return (
    <div className="overview">
      <section className="welcome-section">
        <div>
          <div className="eyebrow">
            <span className="status-dot" />
            YOUR PRIVATE AI WORKSPACE
          </div>

          <h1>
            Intelligence, <span>on your terms.</span>
          </h1>

          <p>
            Work with your documents, explore ideas, and get things
            done — privately.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={() => onNavigate("assistant")}
        >
          <span>✳</span>
          Start a conversation
          <span>→</span>
        </button>
      </section>

      <section className="section-heading">
        <div>
          <h2>Your workspace</h2>
          <p>Everything you need, in one place.</p>
        </div>
      </section>

      <div className="workspace-grid">
        <WorkspaceCard
          icon="✳"
          title="AI Assistant"
          description="Think, write, analyze and solve problems with your private AI."
          link="Start chatting"
          onClick={() => onNavigate("assistant")}
          featured
        />

        <WorkspaceCard
          icon="▤"
          title="Your documents"
          description="Upload, organize and interact with your knowledge base."
          link="Manage documents"
          onClick={() => onNavigate("documents")}
        />

        <WorkspaceCard
          icon="⌕"
          title="Knowledge Search"
          description="Find relevant information across your private documents."
          link="Explore knowledge"
          onClick={() => onNavigate("search")}
        />

        <WorkspaceCard
          icon="▧"
          title="File Generators"
          description="Create documents, spreadsheets and presentations."
          link="Create files"
          onClick={() => onNavigate("generators")}
        />
      </div>

      <div className="bottom-grid">
        <section className="panel quick-panel">
          <div className="section-heading">
            <div>
              <h2>Quick actions</h2>
              <p>Jump straight into your workflow.</p>
            </div>
          </div>

          <div className="quick-actions">
            <button onClick={() => onNavigate("assistant")}>
              <span>✳</span>
              Ask AI anything
              <span>→</span>
            </button>

            <button onClick={() => onNavigate("documents")}>
              <span>＋</span>
              Upload a document
              <span>→</span>
            </button>

            <button onClick={() => onNavigate("generators")}>
              <span>▧</span>
              Generate a file
              <span>→</span>
            </button>

            <button onClick={() => onNavigate("monitor")}>
              <span>◉</span>
              Check system health
              <span>→</span>
            </button>
          </div>
        </section>

        <section className="panel system-panel">
          <div className="section-heading">
            <div>
              <h2>System overview</h2>
              <p>Your local AI environment.</p>
            </div>

            <button
              className="view-link"
              onClick={() => onNavigate("monitor")}
            >
              Details →
            </button>
          </div>

          <SystemRow label="Backend API" value="Local" />
          <SystemRow label="AI Engine" value="Ollama" />
          <SystemRow label="Model" value="Qwen 2.5 · 3B" />
          <SystemRow label="Privacy" value="On-device" />
        </section>
      </div>

      <footer className="dashboard-footer">
        <span>SOVEREIGNAI</span>
        <span>
          Private AI. Local intelligence. Zero data leakage.
        </span>
      </footer>
    </div>
  );
}

function WorkspaceCard({
  icon,
  title,
  description,
  link,
  onClick,
  featured,
}) {
  return (
    <button
      className={`workspace-card ${featured ? "assistant-card" : ""}`}
      onClick={onClick}
    >
      <div className="card-icon">{icon}</div>

      <span className="card-arrow">↗</span>

      <h3>{title}</h3>

      <p>{description}</p>

      <span className="card-link">
        {link} <span>→</span>
      </span>
    </button>
  );
}

function SystemRow({ label, value }) {
  return (
    <div className="system-row">
      <span className="system-label">
        <span className="status-dot" />
        {label}
      </span>

      <span className="system-value">{value}</span>
    </div>
  );
}

/* ================================
   AI ASSISTANT
================================ */

function AssistantPage() {
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [history, setHistory] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [activeChat, setActiveChat] = useState(null);
  const [conversationId, setConversationId] = useState(null);
  const [listening, setListening] = useState(false);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const API_BASE = "http://127.0.0.1:8001";

  useEffect(() => {
    loadConversations();
  }, []);

  async function loadConversations() {
    try {
      const response = await fetch(
        `${API_BASE}/api/v1/chat/conversations`
      );

      if (!response.ok) {
        throw new Error("Unable to load conversations.");
      }

      const data = await response.json();
      const conversations = data.conversations || [];

      setHistory(
        conversations.map((chat) => ({
          id: chat.id,
          title: chat.title || "New conversation",
        }))
      );
    } catch (err) {
      console.error("Conversation history error:", err);
    }
  }

  const suggestions = [
    "Summarize my uploaded documents",
    "Explain a technical concept",
    "Help me write a professional email",
    "Analyze information from my knowledge base",
  ];

  function newConversation() {
    setMessages([]);
    setMessage("");
    setConversationId(null);
    setError("");
    setActiveChat(null);
    setListening(false);
  }

  async function openConversation(chat) {
    try {
      setError("");

      const response = await fetch(
        `${API_BASE}/api/v1/chat/conversations/${chat.id}`
      );

      if (!response.ok) {
        throw new Error("Unable to open this conversation.");
      }

      const data = await response.json();

      setConversationId(chat.id);
      setMessages(data.messages || []);
      setMessage("");
      setActiveChat(chat.id);
    } catch (err) {
      setError(err.message || "Unable to open conversation.");
    }
  }

  async function renameConversation(chat) {
    const newTitle = window.prompt("Enter a new conversation title:", chat.title);

    if (!newTitle || !newTitle.trim()) return;

    try {
      const response = await fetch(
        `${API_BASE}/api/v1/chat/conversations/${chat.id}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ title: newTitle.trim() }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to rename conversation.");
      }

      setHistory((previous) =>
        previous.map((item) =>
          item.id === chat.id
            ? { ...item, title: data.title }
            : item
        )
      );
    } catch (err) {
      setError(err.message);
    }
  }
  async function deleteConversation(chat, event) {
    event.stopPropagation();

    const confirmed = window.confirm(
      `Delete "${chat.title}"? This cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setError("");

      const response = await fetch(
        `${API_BASE}/api/v1/chat/conversations/${chat.id}`,
        { method: "DELETE" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to delete conversation.");
      }

      setHistory((previous) =>
        previous.filter((item) => item.id !== chat.id)
      );

      if (conversationId === chat.id) {
        setMessages([]);
        setConversationId(null);
        setActiveChat(null);
        setMessage("");
      }

    } catch (err) {
      setError(err.message || "Unable to delete conversation.");
    }
  }
  async function sendMessage(event) {
    event.preventDefault();

    const value = message.trim();
    if (!value || sending) return;

    setError("");
    setMessage("");
    setSending(true);

    setMessages((previous) => [
      ...previous,
      { role: "user", content: value, timestamp: new Date() },
    ]);

    try {
      const response = await fetch(
        `${API_BASE}/api/v1/chat/send`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: value,
            conversation_id: conversationId,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to get an AI response."
        );
      }

      if (!data.answer) {
        throw new Error("The AI returned an empty response.");
      }

      setConversationId(data.conversation_id);
      setActiveChat(data.conversation_id);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          timestamp: new Date(),
          sources: data.sources || [],
          citations: data.citations || [],
          grounded: data.grounded,
          verification: data.verification,
        },
      ]);

      await loadConversations();

    } catch (err) {
      setError(err.message || "Unable to connect to SovereignAI.");
    } finally {
      setSending(false);
    }
  }

  function speakResponse(text) {
    if (!("speechSynthesis" in window)) {
      setError("Voice output is not supported in this browser.");
      return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);
    speech.lang = "en-IN";
    speech.rate = 1;
    speech.pitch = 1;

    window.speechSynthesis.speak(speech);
  }
  function startVoiceInput() {
    if (listening || sending) return;

    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setError("Voice input is not supported. Please use Chrome or Edge.");
      return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
      setListening(true);
      setError("");
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript.trim();

      if (transcript) {
        setMessage((previous) =>
          previous ? `${previous} ${transcript}` : transcript
        );
      }
    };

    recognition.onerror = (event) => {
      setListening(false);

      const errors = {
        "not-allowed": "Microphone permission denied. Allow microphone access in your browser.",
        "no-speech": "No speech detected. Please try again.",
        "audio-capture": "Microphone not found. Check your microphone connection.",
        "network": "Voice recognition network error. Please try again."
      };

      setError(errors[event.error] || "Voice input failed. Please try again.");
    };

    recognition.onend = () => setListening(false);

    try {
      recognition.start();
    } catch (err) {
      setListening(false);
      setError("Unable to start voice input. Please try again.");
    }
  }

  return (
    <div className="assistant-layout">
      <aside className="chat-history">
        <div className="history-header">
          <div>
            <h2>Conversations</h2>
            <p>Your private chat history</p>
          </div>
          <button onClick={newConversation} title="New conversation">
            ＋
          </button>
        </div>

        <input
          className="history-search"
          type="text"
          placeholder="⌕ Search conversations"
          value={searchQuery}
          onChange={(event) => setSearchQuery(event.target.value)}
        />
        {searchQuery && (
          <button
            className="search-clear"
            onClick={() => setSearchQuery("")}
            title="Clear search"
          >
            ×
          </button>
        )}

        <p className="history-label">RECENT</p>

        {history.filter((item) => item.title.toLowerCase().includes(searchQuery.toLowerCase())).map((item) => (
          <div className="history-row" key={item.id}>
            <button
              className={`history-item ${
                activeChat === item.id ? "selected" : ""
              }`}
              onClick={() => openConversation(item)}
            >
              <span>◷</span>
              <span>{item.title}</span>
            </button>

            <button
              className="history-rename"
              title="Rename conversation"
              aria-label={`Rename ${item.title}`}
              onClick={(event) => {
                event.stopPropagation();
                renameConversation(item);
              }}
            >
              ✎
            </button>

            <button
              className="history-delete"
              title="Delete conversation"
              aria-label={`Delete ${item.title}`}
              onClick={(event) => deleteConversation(item, event)}
            >
              ×
            </button>
          </div>
        ))}

        <div className="history-bottom">
          <span className="status-dot" />
          Stored in your local workspace
        </div>
      </aside>

      <section className="chat-main">
        <header className="chat-header">
          <div>
            <h2>AI Assistant</h2>
            <p>Private intelligence, powered locally</p>
          </div>
          <div className="model-indicator">
            <span className="status-dot" />
            Qwen 2.5 · 3B
          </div>
        </header>

        <div className="chat-content">
          {messages.length === 0 ? (
            <div className="chat-welcome">
              <div className="assistant-symbol">✳</div>
              <h1>How can I help you today?</h1>
              <p>
                Ask questions, explore ideas, or work with
                your private documents.
              </p>

              <div className="suggestion-grid">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => setMessage(suggestion)}
                  >
                    <span>✳</span>
                    {suggestion}
                    <span className="suggestion-arrow">↗</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((item, index) => (
                <div
                  key={index}
                  className={`message-row ${item.role}`}
                >
                  <div className="message-avatar">
                    {item.role === "user" ? "H" : "✳"}
                  </div>

                  <div className="message-bubble">
                    <span className="message-role">
                      {item.role === "user" ? "You" : "SovereignAI"}
                    </span>
                    <p>{item.content}</p>

                    {item.timestamp && (
                      <span className="message-timestamp">
                        {new Date(item.timestamp).toLocaleTimeString([], {
                          hour: "2-digit",
                          minute: "2-digit"
                        })}
                      </span>
                    )}

                    {item.role === "assistant" && (
                      <button
                        type="button"
                        className="speak-button"
                        onClick={() => speakResponse(item.content)}
                        title="Listen to response"
                      >
                        🔊 Listen
                      </button>
                    )}

                    {item.role === "assistant" &&
                      item.sources?.length > 0 && (
                        <details>
                          <summary>View sources</summary>
                          {item.sources.map((source, sourceIndex) => (
                            <p key={sourceIndex}>
                              {source.filename ||
                                source.document_name ||
                                JSON.stringify(source)}
                            </p>
                          ))}
                        </details>
                      )}

                    {item.role === "assistant" && (
                      <button
                        type="button"
                        className="copy-button"
                        onClick={() => {
                          navigator.clipboard.writeText(item.content)
                            .then(() => alert("Response copied!"))
                            .catch(() => alert("Unable to copy response."));
                        }}
                        title="Copy response"
                      >
                        📋 Copy
                      </button>
                    )}
                  </div>
                </div>
              ))}

              {sending && (
                <div className="message-row assistant">
                  <div className="message-avatar">✳</div>
                  <div className="message-bubble">
                    <span className="message-role">SovereignAI</span>
                    <p>Thinking...</p>
                  </div>
                </div>
              )}
            </div>
          )}

          {error && (
            <div className="backend-notice">
              {error}
            </div>
          )}
        </div>

        <div className="chat-composer-area">
          <form className="chat-composer" onSubmit={sendMessage}>
            <textarea
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Message your private AI..."
              rows={2}
              disabled={sending}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  event.currentTarget.form.requestSubmit();
                }
              }}
            />

            <div className="composer-toolbar">
              <span className="composer-hint">
                Private local conversation
              </span>

              <div className="composer-actions">
                <button
                  type="button"
                  className={`voice-button ${
                    listening ? "recording" : ""
                  }`}
                  onClick={startVoiceInput}
                  title="Voice input"
                  disabled={sending}
                >
                  {listening ? "● Listening" : "🎙 Voice"}
                </button>

                <button
                  type="submit"
                  className="send-button"
                  disabled={!message.trim() || sending}
                  title="Send message"
                >
                  {sending ? "…" : "↑"}
                </button>
              </div>
            </div>
          </form>

          <p className="composer-disclaimer">
            AI responses may contain mistakes. Your data stays
            within your configured local environment.
          </p>
        </div>
      </section>
    </div>
  );
}
/* ================================
   PLACEHOLDER PAGES
================================ */



function DocumentsPage() {
  const API = "http://127.0.0.1:8001";
  const [docs, setDocs] = useState([]);
  const [selected, setSelected] = useState("");
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    try {
      const r = await fetch(`${API}/api/v1/documents/`);
      const data = await r.json();
      if (!r.ok) throw new Error(data.detail || "Could not load documents.");
      const list = data.documents || [];
      setDocs(list);
      if (selected && !list.some(d => d.id === selected)) {
        setSelected("");
      }
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => { refresh(); }, []);

  async function upload() {
    if (!file) return setError("Choose a PDF first.");
    setBusy(true);
    setError("");
    setAnswer("");

    try {
      const form = new FormData();
      form.append("file", file);

      const r = await fetch(`${API}/api/v1/documents/upload`, {
        method: "POST",
        body: form
      });
      const data = await r.json();

      if (!r.ok) throw new Error(data.detail || data.message || "Upload failed.");

      setFile(null);
      const updated = await fetch(`${API}/api/v1/documents/`);
      const result = await updated.json();
      const list = result.documents || [];
      setDocs(list);

      const uploaded = list.find(d => d.id === data.id) || list[0];
      if (uploaded) setSelected(uploaded.id);

      setAnswer("PDF uploaded successfully. Select it and ask a question.");
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function ask(e) {
    e.preventDefault();
    if (!selected) return setError("Select a PDF first.");
    if (!question.trim()) return;

    setBusy(true);
    setError("");
    setAnswer("");

    try {
      const r = await fetch(`${API}/api/v1/documents/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ document_id: selected, question })
      });
      const data = await r.json();

      if (!r.ok) throw new Error(data.detail || "Could not answer question.");

      setAnswer(data.answer || data.response || JSON.stringify(data, null, 2));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function deleteDocument(doc) {
    if (!window.confirm(`Delete "${doc.filename}" permanently?`)) return;

    setError("");
    try {
      const r = await fetch(`${API}/api/v1/documents/${doc.id}`, {
        method: "DELETE"
      });
      const data = await r.json();

      if (!r.ok) throw new Error(data.detail || "Delete failed.");

      if (selected === doc.id) {
        setSelected("");
        setAnswer("");
      }

      await refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  function formatSize(bytes) {
    if (bytes == null) return "Size unavailable";
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function formatDate(value) {
    if (!value) return "Date unavailable";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString();
  }

  const filteredDocs = docs.filter(d =>
    (d.filename || "").toLowerCase().includes(search.toLowerCase())
  );

  const panel = {
    background: "#17221a",
    border: "1px solid #34483a",
    borderRadius: 14,
    padding: 22,
    marginBottom: 20
  };

  const field = {
    width: "100%",
    boxSizing: "border-box",
    padding: 13,
    borderRadius: 9,
    background: "#101713",
    color: "#e5eee7",
    border: "1px solid #405443",
    fontSize: 14
  };

  const actionButton = {
    padding: "10px 16px",
    borderRadius: 8,
    border: "1px solid #526b58",
    background: "#26382b",
    color: "#dce9df",
    cursor: "pointer",
    fontWeight: 600
  };

  return (
    <div style={{ maxWidth: 1050, margin: "25px auto", padding: 20, color: "#e5eee7" }}>
      <div style={{ marginBottom: 28 }}>
        <h1 style={{ marginBottom: 8 }}>Document Management</h1>
        <p style={{ color: "#9bb2a1", margin: 0 }}>
          Manage your private documents and interact with your PDFs.
        </p>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))",
        gap: 14,
        marginBottom: 22
      }}>
        <div style={panel}>
          <p style={{ color: "#9bb2a1", margin: 0 }}>Total documents</p>
          <h2 style={{ marginBottom: 0 }}>{docs.length}</h2>
        </div>
        <div style={panel}>
          <p style={{ color: "#9bb2a1", margin: 0 }}>PDF documents</p>
          <h2 style={{ marginBottom: 0 }}>
            {docs.filter(d => (d.file_type || "").toLowerCase().includes("pdf") ||
              (d.filename || "").toLowerCase().endsWith(".pdf")).length}
          </h2>
        </div>
      </div>

      <section style={panel}>
        <h3 style={{ marginTop: 0 }}>Upload a Document</h3>
        <p style={{ color: "#9bb2a1", fontSize: 13 }}>
          Add a document to your private AI workspace.
        </p>
        <input
          type="file"
          accept=".pdf,.docx,.pptx,.txt,.png,.jpg,.jpeg,.bmp,.tiff,.tif"
          onChange={e => setFile(e.target.files[0] || null)}
          style={{ ...field, marginBottom: 14 }}
        />
        <button
          style={actionButton}
          disabled={busy || !file}
          onClick={upload}
        >
          {busy ? "Please wait..." : "Upload Document"}
        </button>
      </section>

      <section style={panel}>
        <div style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 12,
          flexWrap: "wrap"
        }}>
          <div>
            <h3 style={{ margin: 0 }}>Your document library</h3>
            <p style={{ color: "#9bb2a1", fontSize: 13 }}>Search and manage uploaded files.</p>
          </div>
          <button style={actionButton} onClick={refresh}>Refresh</button>
        </div>

        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Search by filename..."
          style={{ ...field, margin: "12px 0 18px" }}
        />

        {filteredDocs.length === 0 ? (
          <p style={{ color: "#9bb2a1", textAlign: "center", padding: 25 }}>
            {docs.length ? "No matching documents found." : "No documents uploaded yet."}
          </p>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(230px, 1fr))", gap: 14 }}>
            {filteredDocs.map(doc => (
              <div key={doc.id} style={{
                background: "#101713",
                border: "1px solid #34483a",
                borderRadius: 12,
                padding: 17,
                minWidth: 0
              }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                  <strong style={{ overflowWrap: "anywhere" }}>{doc.filename}</strong>
                  <span style={{ color: "#a8c9ad", fontSize: 12 }}>
                    {(doc.file_type || "FILE").toUpperCase()}
                  </span>
                </div>
                <p style={{ color: "#9bb2a1", fontSize: 13 }}>
                  {formatSize(doc.file_size)}
                </p>
                <p style={{ color: "#9bb2a1", fontSize: 13 }}>
                  Uploaded: {formatDate(doc.created_at)}
                </p>
                <p style={{ fontSize: 13 }}>
                  Status: <span style={{ color: "#a8c9ad" }}>{doc.status || "Unknown"}</span>
                </p>
                <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                  <button
                    style={actionButton}
                    onClick={() => {
                      setSelected(doc.id);
                      setAnswer("");
                      setError("");
                    }}
                  >
                    {selected === doc.id ? "Selected" : "Select"}
                  </button>
                  <button
                    style={{ ...actionButton, borderColor: "#754747", color: "#ffaaaa" }}
                    onClick={() => deleteDocument(doc)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      <section style={panel}>
        <h3 style={{ marginTop: 0 }}>Ask your PDF</h3>
        <select
          value={selected}
          onChange={e => { setSelected(e.target.value); setAnswer(""); }}
          style={field}
        >
          <option value="">Select a PDF document</option>
          {docs.filter(d =>
            (d.filename || "").toLowerCase().endsWith(".pdf") ||
            (d.file_type || "").toLowerCase().includes("pdf")
          ).map(d => (
            <option key={d.id} value={d.id}>{d.filename}</option>
          ))}
        </select>

        <form onSubmit={ask}>
          <textarea
            rows={3}
            value={question}
            onChange={e => setQuestion(e.target.value)}
            placeholder="Ask a question about the selected PDF..."
            style={{ ...field, marginTop: 14, resize: "vertical", lineHeight: 1.6 }}
          />
          <button
            style={{ ...actionButton, marginTop: 12 }}
            disabled={busy || !selected}
          >
            {busy ? "Thinking..." : "Ask question"}
          </button>
        </form>
      </section>

      {error && <p style={{ color: "#ff9292" }}>{error}</p>}

      {answer && (
        <section style={panel}>
          <h3 style={{ marginTop: 0 }}>AI Answer</h3>
          <pre style={{ whiteSpace: "pre-wrap", fontFamily: "inherit", lineHeight: 1.7 }}>
            {answer}
          </pre>
        </section>
      )}
    </div>
  );
}


function AIToolsPage() {
  const API = "http://127.0.0.1:8001";
  const [tool, setTool] = useState("summarize");
  const [input, setInput] = useState("");
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function runTool() {
    if (!input.trim()) {
      setError("Please enter some text.");
      return;
    }

    setLoading(true);
    setError("");
    setResult("");

    const prompts = {
      summarize: `Summarize this text using clear key points:\n\n${input}`,
      rewrite: `Rewrite this text professionally with correct grammar:\n\n${input}`,
      email: `Create a professional email from these instructions. Include a subject, greeting, body and closing:\n\n${input}`
    };

    try {
      const response = await fetch(`${API}/api/v1/chat/send`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: prompts[tool] })
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "AI request failed.");
      if (!data.answer) throw new Error("Empty AI response.");

      setResult(data.answer);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 900, margin: "auto", padding: 24 }}>
      <h1>AI Tools</h1>
      <p style={{ color: "#9bb2a1" }}>
        Summarize, rewrite and create professional emails using local AI.
      </p>

      <div style={{ background: "#14251d", padding: 24, borderRadius: 14 }}>
        <label>Choose your tool</label>
        <select
          value={tool}
          onChange={e => {
            setTool(e.target.value);
            setResult("");
            setError("");
          }}
          style={{ display: "block", width: "100%", padding: 12, margin: "10px 0 20px" }}
        >
          <option value="summarize">Text Summarizer</option>
          <option value="rewrite">Text Rewriter</option>
          <option value="email">Email Generator</option>
        </select>

        <label>Enter text or instructions</label>
        <textarea
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder="Paste text or describe what you need..."
          rows={8}
          style={{ display: "block", boxSizing: "border-box", width: "100%", padding: 14, marginTop: 10, marginBottom: 20, borderRadius: 8 }}
        />

        <button className="primary-button" onClick={runTool} disabled={loading}>
          {loading ? "Processing..." : "Run AI Tool"}
        </button>

        {error && <p style={{ color: "#ff9999" }}>{error}</p>}

        {result && (
          <div style={{ marginTop: 24, padding: 20, background: "#0d1913", borderRadius: 10 }}>
            <h3>Generated Result</h3>
            <pre style={{ whiteSpace: "pre-wrap", fontFamily: "inherit", lineHeight: 1.7 }}>{result}</pre>
            <button className="primary-button" onClick={() => navigator.clipboard.writeText(result)}>
              Copy Result
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
function PlaceholderPage({ page, onNavigate }) {
  const icons = navigation
    .flatMap((group) => group.items)
    .reduce((result, item) => {
      result[item.id] = item.icon;
      return result;
    }, {});

  return (
    <div className="placeholder-page">
      <div className="placeholder-icon">
        {icons[page] || "✳"}
      </div>

      <h2>{pageTitles[page]}</h2>

      <p>This workspace is ready for implementation.</p>

      <button
        className="primary-button"
        onClick={() => onNavigate("overview")}
      >
        Back to overview
      </button>
    </div>
  );
}

export default App;


























function PowerPointGeneratorPage() {
  const API = "http://127.0.0.1:8001";
  const [topic, setTopic] = useState("");
  const [format, setFormat] = useState("pdf");
  const [count, setCount] = useState(5);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [downloadUrl, setDownloadUrl] = useState("");

  async function generate() {
    if (!topic.trim()) {
      setMessage("Please enter a topic.");
      return;
    }

    setLoading(true);
    setMessage("Generating your file with local AI...");
    setDownloadUrl("");

    try {
      let prompt = "";
      if (format === "powerpoint") {
        prompt = `Create exactly ${count} informative slides about ${topic}. Return ONLY a JSON array of objects with title and content fields.`;
      } else if (format === "excel") {
        prompt = `Create a useful spreadsheet about ${topic}. Return ONLY valid JSON with sheet_name and rows fields. Rows must be an array of arrays. Include a header row.`;
      } else if (format === "word" || format === "pdf") {
        prompt = `Write a detailed, well-structured document about ${topic}. Return ONLY valid JSON with title and paragraphs fields. paragraphs must be an array of strings.`;
      } else {
        prompt = `Write a clear, detailed text document about ${topic}.`;
      }

      const aiResponse = await fetch(`${API}/api/v1/chat/send`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: prompt })
      });

      const aiData = await aiResponse.json();
      if (!aiResponse.ok) throw new Error(aiData.detail || "AI generation failed.");

      const raw = String(aiData.answer || "").trim();
      if (!raw) throw new Error("AI returned an empty response.");

      const clean = raw.replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "").trim();
      let endpoint = "";
      let payload = {};

      if (format === "txt") {
        endpoint = "text";
        payload = { filename: "AI_Generated_Text", title: topic, content: raw };
      } else {
        const parsedText = clean.match(/(\[[\s\S]*\]|\{[\s\S]*\})/);
        if (!parsedText) throw new Error("AI did not return valid structured content.");
        const data = JSON.parse(parsedText[0]);

        if (format === "powerpoint") {
          endpoint = "powerpoint";
          payload = { filename: "AI_Presentation", slides: data };
        } else if (format === "excel") {
          endpoint = "excel";
          payload = { filename: "AI_Spreadsheet", sheet_name: data.sheet_name || "AI Data", rows: data.rows };
        } else {
          endpoint = format;
          payload = {
            filename: "AI_Document",
            title: data.title || topic,
            paragraphs: data.paragraphs
          };
        }
      }

      const fileResponse = await fetch(`${API}/api/v1/files/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      const fileData = await fileResponse.json();
      if (!fileResponse.ok) throw new Error(fileData.detail || "File creation failed.");

      setDownloadUrl(`${API}/api/v1/files/download/${fileData.file_id}`);
      setMessage("Your file is ready!");
    } catch (error) {
      setMessage(error.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  const extensions = {
    pdf: "PDF", word: "DOCX", excel: "XLSX",
    powerpoint: "PPTX", txt: "TXT"
  };

  return (
    <div style={{ maxWidth: 850, margin: "auto", padding: 24 }}>
      <h1>AI File Generator</h1>
      <p style={{ color: "#9bb2a1" }}>Create files privately using your local AI.</p>
      <div style={{ background: "#14251d", padding: 24, borderRadius: 14 }}>
        <label>Choose file format</label>
        <select value={format} onChange={e => setFormat(e.target.value)}
          style={{ display: "block", width: "100%", marginTop: 10, marginBottom: 20, padding: 12 }}>
          <option value="pdf">PDF Document (.pdf)</option>
          <option value="word">Word Document (.docx)</option>
          <option value="excel">Excel Spreadsheet (.xlsx)</option>
          <option value="powerpoint">PowerPoint Presentation (.pptx)</option>
          <option value="txt">Text File (.txt)</option>
        </select>

        <label>What should the AI create?</label>
        <textarea value={topic} onChange={e => setTopic(e.target.value)}
          placeholder="Example: Artificial Intelligence in Healthcare"
          rows={5} style={{ display: "block", width: "100%", marginTop: 10, marginBottom: 20, padding: 12, borderRadius: 8 }} />

        {format === "powerpoint" && <>
          <label>Number of slides</label>
          <select value={count} onChange={e => setCount(Number(e.target.value))}
            style={{ display: "block", marginTop: 10, marginBottom: 20, padding: 10 }}>
            {[3, 5, 7, 10].map(n => <option key={n} value={n}>{n} slides</option>)}
          </select>
        </>}

        <button className="primary-button" onClick={generate} disabled={loading}>
          {loading ? "Generating..." : "Generate File"}
        </button>

        {message && <p style={{ marginTop: 18 }}>{message}</p>}
        {downloadUrl && <a href={downloadUrl} style={{ color: "#8ee6ad", display: "block", marginTop: 12 }}>
          Download your {extensions[format]} file
        </a>}
      </div>
    </div>
  );
}












