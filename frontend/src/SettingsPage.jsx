import { useEffect, useState } from "react";
import "./SettingsPage.css";

const API = "http://127.0.0.1:8001";

export default function SettingsPage() {
  const [info, setInfo] = useState(null);
  const [models, setModels] = useState(null);
  const [vectors, setVectors] = useState(null);
  const [tools, setTools] = useState(null);
  const [selectedModel, setSelectedModel] = useState("");
  const [savingModel, setSavingModel] = useState(false);
  const [modelMessage, setModelMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const loadSettings = async () => {
    setLoading(true);
    setError("");

    try {
      const endpoints = [
        "/api/v1/system/",
        "/api/v1/system/models",
        "/api/v1/system/vector-store",
        "/api/v1/system/tools"
      ];

      const responses = await Promise.all(
        endpoints.map(async (endpoint) => {
          const response = await fetch(API + endpoint);
          if (!response.ok) throw new Error(endpoint + " request failed");
          return response.json();
        })
      );

      setInfo(responses[0]);
      setModels(responses[1]);
      setSelectedModel(responses[1].default_model || "");
      setVectors(responses[2]);
      setTools(responses[3]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const selectModel = async () => {
    setSavingModel(true);
    setModelMessage("");
    setError("");

    try {
      const response = await fetch(API + "/api/v1/system/models/select", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ model: selectedModel })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Model selection failed");
      }

      setModelMessage("Active model changed to " + data.selected_model);
      await loadSettings();
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingModel(false);
    }
  };

  const formatSize = (bytes) => {
    return (bytes / (1024 ** 3)).toFixed(2) + " GB";
  };

  if (loading) {
    return <div className="settings-page">Loading settings...</div>;
  }

  return (
    <div className="settings-page">
      <div className="settings-header">
        <div>
          <h2>Settings</h2>
          <p>Application configuration and local AI environment</p>
        </div>
        <button className="settings-refresh" onClick={loadSettings}>
          ↻ Refresh
        </button>
      </div>

      {error && <div className="settings-error">{error}</div>}

      {info && (
        <section className="settings-panel">
          <h3>Application Information</h3>
          <div className="settings-row">
            <span>Project Name</span>
            <strong>{info.project}</strong>
          </div>
          <div className="settings-row">
            <span>Version</span>
            <strong>{info.version}</strong>
          </div>
          <div className="settings-row">
            <span>Description</span>
            <strong>{info.description}</strong>
          </div>
          <div className="settings-row">
            <span>Environment</span>
            <strong>{info.environment}</strong>
          </div>
        </section>
      )}

      {models && (
        <section className="settings-panel">
          <div className="settings-section-heading">
            <h3>AI Model Configuration</h3>
            <span className={models.connected ? "settings-connected" : "settings-disconnected"}>
              {models.connected ? "● Connected" : "● Disconnected"}
            </span>
          </div>

          <div className="settings-row">
            <span>AI Provider</span>
            <strong>{models.provider}</strong>
          </div>

          <div className="settings-row">
            <span>Active Model</span>
            <strong>{models.default_model}</strong>
          </div>

          <h4>Select Default AI Model</h4>

          <select
            value={selectedModel}
            onChange={(event) => setSelectedModel(event.target.value)}
            disabled={!models.connected || savingModel}
          >
            {models.models.map((model) => (
              <option key={model.name} value={model.name}>
                {model.name}
              </option>
            ))}
          </select>

          <button
            className="settings-refresh"
            onClick={selectModel}
            disabled={
              !models.connected ||
              !selectedModel ||
              selectedModel === models.default_model ||
              savingModel
            }
          >
            {savingModel ? "Applying..." : "Apply Model"}
          </button>

          {modelMessage && (
            <p className="settings-connected">{modelMessage}</p>
          )}

          <h4>Installed Models ({models.models.length})</h4>

          {models.models.length === 0 ? (
            <p className="settings-muted">No models available.</p>
          ) : (
            models.models.map((model) => (
              <div className="settings-model" key={model.name}>
                <div>
                  <strong>{model.name}</strong>
                  <p>{formatSize(model.size)}</p>
                </div>
                {model.name === models.default_model && (
                  <span className="settings-default">ACTIVE</span>
                )}
              </div>
            ))
          )}
        </section>
      )}

      {info && (
        <section className="settings-panel">
          <h3>Embedding Configuration</h3>
          <div className="settings-row">
            <span>Embedding Model</span>
            <strong>{info.embedding_model}</strong>
          </div>
          <div className="settings-row">
            <span>Vector Provider</span>
            <strong>FAISS</strong>
          </div>
        </section>
      )}

      {vectors && (
        <section className="settings-panel">
          <h3>Knowledge Base</h3>
          <div className="settings-row">
            <span>Total Vectors</span>
            <strong>{vectors.total_vectors}</strong>
          </div>
          <div className="settings-row">
            <span>Embedding Dimensions</span>
            <strong>{vectors.embedding_dimension}</strong>
          </div>
          <div className="settings-row">
            <span>Vector Store</span>
            <strong>FAISS</strong>
          </div>
          <div className="settings-row">
            <span>Storage</span>
            <strong className="settings-path">{vectors.storage_directory}</strong>
          </div>
        </section>
      )}

      {tools && (
        <section className="settings-panel">
          <h3>Registered AI Tools ({tools.total})</h3>
          {tools.tools.map((tool) => (
            <div className="settings-tool" key={tool.name}>
              <strong>{tool.name}</strong>
              <p>{tool.description}</p>
            </div>
          ))}
          {tools.total === 0 && (
            <p className="settings-muted">No tools registered.</p>
          )}
        </section>
      )}

      {info && (
        <section className="settings-panel">
          <h3>Privacy and Security</h3>
          <div className="settings-row">
            <span>Deployment Mode</span>
            <strong>{info.privacy}</strong>
          </div>
          <div className="settings-row">
            <span>AI Inference Provider</span>
            <strong>Local Ollama</strong>
          </div>
          <div className="settings-row">
            <span>External AI API</span>
            <strong>Not configured in this settings API</strong>
          </div>
        </section>
      )}

      <p className="settings-muted">
        Settings are loaded from the local SovereignAI backend.
      </p>
    </div>
  );
}
