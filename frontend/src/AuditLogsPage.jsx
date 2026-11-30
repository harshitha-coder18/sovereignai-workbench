import { useState } from "react";
import "./AuditLogsPage.css";

const API_BASE = "http://127.0.0.1:8001";

function AuditLogsPage() {
  const [token, setToken] = useState("");
  const [showToken, setShowToken] = useState(false);
  const [logs, setLogs] = useState([]);
  const [eventType, setEventType] = useState("");
  const [limit, setLimit] = useState(100);
  const [loading, setLoading] = useState(false);
  const [authenticated, setAuthenticated] = useState(false);
  const [error, setError] = useState("");

  async function fetchLogs(currentToken = token) {
    if (!currentToken.trim()) {
      setError("Enter your administrator token.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const params = new URLSearchParams({ limit: String(limit) });
      if (eventType.trim()) params.set("event_type", eventType.trim());

      const response = await fetch(
        `${API_BASE}/api/v1/admin/audit/?${params.toString()}`,
        {
          headers: { "X-Admin-Token": currentToken },
        }
      );

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(
          data.detail || `Request failed (${response.status})`
        );
      }

      const data = await response.json();
      setLogs(data.logs || []);
      setAuthenticated(true);
    } catch (err) {
      setError(err.message || "Unable to load audit logs.");
      setAuthenticated(false);
      setLogs([]);
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    setToken("");
    setLogs([]);
    setAuthenticated(false);
    setError("");
  }

  function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
  }

  return (
    <div className="audit-page">
      <div className="audit-header">
        <div>
          <h2>Audit Logs</h2>
          <p>Review and monitor recorded system activities.</p>
        </div>
        {authenticated && (
          <button className="audit-secondary-button" onClick={logout}>
            Lock / Logout
          </button>
        )}
      </div>

      {!authenticated && (
        <section className="audit-panel">
          <h3>Administrator Authentication</h3>
          <p className="audit-muted">
            Enter your administrator token to access protected audit records.
          </p>

          <form
            className="audit-auth-form"
            onSubmit={(event) => {
              event.preventDefault();
              fetchLogs();
            }}
          >
            <input
              type={showToken ? "text" : "password"}
              value={token}
              onChange={(event) => setToken(event.target.value)}
              placeholder="Enter administrator token"
              autoComplete="off"
            />
            <button
              type="button"
              className="audit-secondary-button"
              onClick={() => setShowToken(!showToken)}
            >
              {showToken ? "Hide" : "Show"}
            </button>
            <button type="submit" disabled={loading || !token.trim()}>
              {loading ? "Verifying..." : "Unlock Audit Logs"}
            </button>
          </form>
        </section>
      )}

      {error && <div className="audit-error">{error}</div>}

      {authenticated && (
        <>
          <div className="audit-stats">
            <div className="audit-stat-card">
              <span>Loaded Records</span>
              <strong>{logs.length}</strong>
            </div>
            <div className="audit-stat-card">
              <span>Successful Events</span>
              <strong>
                {logs.filter((log) => log.status === "success").length}
              </strong>
            </div>
            <div className="audit-stat-card">
              <span>Failed Events</span>
              <strong>
                {logs.filter((log) => log.status !== "success").length}
              </strong>
            </div>
          </div>

          <section className="audit-panel">
            <div className="audit-toolbar">
              <div>
                <h3>Activity Records</h3>
                <p className="audit-muted">
                  Latest records are displayed first.
                </p>
              </div>
              <div className="audit-filters">
                <input
                  value={eventType}
                  onChange={(event) => setEventType(event.target.value)}
                  placeholder="Filter by event type"
                />
                <select
                  value={limit}
                  onChange={(event) => setLimit(Number(event.target.value))}
                >
                  <option value={25}>25 records</option>
                  <option value={50}>50 records</option>
                  <option value={100}>100 records</option>
                  <option value={500}>500 records</option>
                  <option value={1000}>1000 records</option>
                </select>
                <button onClick={() => fetchLogs()} disabled={loading}>
                  {loading ? "Loading..." : "Refresh"}
                </button>
              </div>
            </div>

            {logs.length === 0 ? (
              <div className="audit-empty">No audit records found.</div>
            ) : (
              <div className="audit-table-wrap">
                <table className="audit-table">
                  <thead>
                    <tr>
                      <th>Event</th>
                      <th>Actor</th>
                      <th>Resource ID</th>
                      <th>Status</th>
                      <th>Timestamp</th>
                      <th>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    {logs.map((log) => (
                      <tr key={log.id}>
                        <td>{log.event_type}</td>
                        <td>{log.actor}</td>
                        <td className="audit-id">{log.resource_id || "—"}</td>
                        <td>
                          <span
                            className={
                              log.status === "success"
                                ? "audit-status success"
                                : "audit-status failed"
                            }
                          >
                            {log.status}
                          </span>
                        </td>
                        <td>{formatDate(log.created_at)}</td>
                        <td>
                          <details>
                            <summary>View</summary>
                            <pre>{JSON.stringify(log.details || {}, null, 2)}</pre>
                          </details>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}

export default AuditLogsPage;
