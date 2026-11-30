import { useEffect, useState } from "react";
import "./SystemMonitorPage.css";

const API = "http://127.0.0.1:8001";

function formatUptime(seconds = 0) {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = Math.floor(seconds % 60);
  return `${hours}h ${minutes}m ${secs}s`;
}

function MetricCard({ title, value, detail, percent }) {
  return (
    <div className="monitor-card">
      <div className="monitor-card-title">{title}</div>
      <div className="monitor-card-value">{value}</div>
      {percent !== undefined && (
        <div className="monitor-progress">
          <div
            className="monitor-progress-fill"
            style={{ width: `${Math.min(percent, 100)}%` }}
          />
        </div>
      )}
      <div className="monitor-card-detail">{detail}</div>
    </div>
  );
}

export default function SystemMonitorPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState("");

  useEffect(() => {
    let active = true;

    const fetchMetrics = async () => {
      try {
        const response = await fetch(`${API}/api/v1/system/resources`);
        if (!response.ok) throw new Error("Unable to fetch system metrics");

        const result = await response.json();

        if (active) {
          setData(result);
          setError("");
          setLastUpdated(new Date().toLocaleTimeString());
        }
      } catch (err) {
        if (active) setError(err.message);
      }
    };

    fetchMetrics();
    const timer = setInterval(fetchMetrics, 5000);

    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  if (!data && !error) {
    return <div className="monitor-page">Loading system metrics...</div>;
  }

  return (
    <div className="monitor-page">
      <div className="monitor-header">
        <div>
          <h2>System Monitor</h2>
          <p>Live performance and resource monitoring</p>
        </div>
        <span className="monitor-live">
          {data?.status === "running" ? "● LIVE" : "● OFFLINE"}
        </span>
      </div>

      {error && <div className="monitor-error">{error}</div>}

      {data && (
        <>
          <div className="monitor-grid">
            <MetricCard
              title="CPU Usage"
              value={`${data.cpu.system_percent}%`}
              detail={`${data.cpu.physical_cores} physical · ${data.cpu.logical_cores} logical cores`}
              percent={data.cpu.system_percent}
            />
            <MetricCard
              title="Memory Usage"
              value={`${data.memory.used_percent}%`}
              detail={`${data.memory.available_gb} GB available of ${data.memory.total_gb} GB`}
              percent={data.memory.used_percent}
            />
            <MetricCard
              title="Disk Usage"
              value={`${data.disk.used_percent}%`}
              detail={`${data.disk.free_gb} GB free of ${data.disk.total_gb} GB`}
              percent={data.disk.used_percent}
            />
            <MetricCard
              title="Backend Memory"
              value={`${data.memory.process_rss_mb} MB`}
              detail="Backend process RAM usage"
            />
          </div>

          <section className="monitor-panel">
            <h3>Backend Status</h3>
            <div className="system-row">
              <span>API Status</span>
              <strong className="monitor-success">{data.status}</strong>
            </div>
            <div className="system-row">
              <span>Process ID</span>
              <strong>{data.process_id}</strong>
            </div>
            <div className="system-row">
              <span>Process Uptime</span>
              <strong>{formatUptime(data.process_uptime_seconds)}</strong>
            </div>
            <div className="system-row">
              <span>CPU Process Usage</span>
              <strong>{data.cpu.process_percent}%</strong>
            </div>
            <div className="system-row">
              <span>Backend Virtual Memory</span>
              <strong>{data.memory.process_vms_mb} MB</strong>
            </div>
            <div className="system-row">
              <span>Last Updated</span>
              <strong>{lastUpdated}</strong>
            </div>
          </section>

          <p className="monitor-refresh">
            Automatically refreshes every 5 seconds.
          </p>
        </>
      )}
    </div>
  );
}
