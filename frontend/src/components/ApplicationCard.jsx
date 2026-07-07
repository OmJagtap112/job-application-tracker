import StatusBadge from "./StatusBadge";

const STATUS_OPTIONS = ["applied", "oa", "interview", "offer", "rejected", "ghosted", "withdrawn"];

export default function ApplicationCard({ application, onStatusChange, onDelete }) {
  const a = application;

  return (
    <div className={`app-card ${a.is_overdue ? "app-card-overdue" : ""}`}>
      <div className="app-card-main">
        <div className="app-card-title">
          <strong>{a.company}</strong>
          <span className="app-card-role">{a.role}</span>
        </div>
        <div className="app-card-meta">
          <StatusBadge status={a.status} />
          <span className="muted">
            applied {a.applied_date} · {a.days_since_last_update}d since last update
          </span>
          {a.is_overdue && <span className="overdue-tag">Follow up ⚠️</span>}
        </div>
        {a.notes && <p className="app-card-notes">{a.notes}</p>}
        <div className="app-card-links">
          {a.job_url && (
            <a href={a.job_url} target="_blank" rel="noreferrer">
              Job posting ↗
            </a>
          )}
          {a.source && <span className="muted"> · via {a.source}</span>}
          {a.salary_range && <span className="muted"> · {a.salary_range}</span>}
        </div>
      </div>

      <div className="app-card-actions">
        <select value={a.status} onChange={(e) => onStatusChange(a.id, e.target.value)}>
          {STATUS_OPTIONS.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <button className="btn-danger" onClick={() => onDelete(a.id)}>Delete</button>
      </div>
    </div>
  );
}
