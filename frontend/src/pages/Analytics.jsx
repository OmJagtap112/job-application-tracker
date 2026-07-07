import { useEffect, useState } from "react";
import { api } from "../api/client";

function StatCard({ label, value, suffix = "" }) {
  return (
    <div className="stat-card">
      <div className="stat-value">{value ?? "—"}{value != null ? suffix : ""}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
}

export default function Analytics() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.analyticsOverview().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error-text">{error}</p>;
  if (!data) return <p className="muted">Loading...</p>;

  if (data.total_applications === 0) {
    return <p className="muted">Add some applications to see your funnel analytics here.</p>;
  }

  return (
    <div>
      <h1>Your Funnel</h1>

      <div className="stat-grid">
        <StatCard label="Total applications" value={data.total_applications} />
        <StatCard label="Response rate" value={data.response_rate} suffix="%" />
        <StatCard label="Interview rate" value={data.interview_rate} suffix="%" />
        <StatCard label="Offer rate" value={data.offer_rate} suffix="%" />
        <StatCard label="Avg. days to first response" value={data.avg_days_to_first_response} />
      </div>

      <h2>Status breakdown</h2>
      <div className="breakdown-list">
        {Object.entries(data.status_breakdown).map(([status, count]) => (
          <div key={status} className="breakdown-row">
            <span>{status}</span>
            <span>{count}</span>
          </div>
        ))}
      </div>

      <h2>Response rate by source</h2>
      <div className="breakdown-list">
        {Object.entries(data.by_source).map(([source, stats]) => (
          <div key={source} className="breakdown-row">
            <span>{source}</span>
            <span>{stats.total} applied · {stats.response_rate}% responded</span>
          </div>
        ))}
      </div>
    </div>
  );
}
