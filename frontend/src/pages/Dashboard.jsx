import { useEffect, useState, useMemo } from "react";
import { api } from "../api/client";
import ApplicationCard from "../components/ApplicationCard";
import ApplicationForm from "../components/ApplicationForm";

export default function Dashboard() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [statusFilter, setStatusFilter] = useState("");
  const [overdueOnly, setOverdueOnly] = useState(false);

  async function load() {
    setLoading(true);
    setError("");
    try {
      const params = {};
      if (statusFilter) params.status = statusFilter;
      if (overdueOnly) params.overdue_only = "true";
      const data = await api.listApplications(params);
      setApplications(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter, overdueOnly]);

  async function handleCreate(form) {
    await api.createApplication(form);
    setShowForm(false);
    load();
  }

  async function handleStatusChange(id, status) {
    setApplications((apps) => apps.map((a) => (a.id === id ? { ...a, status } : a)));
    try {
      await api.updateApplication(id, { status });
      load();
    } catch (err) {
      setError(err.message);
      load();
    }
  }

  async function handleDelete(id) {
    if (!confirm("Delete this application?")) return;
    await api.deleteApplication(id);
    load();
  }

  const overdueCount = useMemo(
    () => applications.filter((a) => a.is_overdue).length,
    [applications]
  );

  return (
    <div>
      <div className="page-header">
        <h1>Your Applications</h1>
        <button onClick={() => setShowForm((s) => !s)}>
          {showForm ? "Close" : "+ Add application"}
        </button>
      </div>

      {overdueCount > 0 && !overdueOnly && (
        <div className="banner-warning">
          {overdueCount} application{overdueCount > 1 ? "s" : ""} overdue for a follow-up.{" "}
          <button className="btn-link" onClick={() => setOverdueOnly(true)}>Show them</button>
        </div>
      )}

      {showForm && (
        <ApplicationForm onSubmit={handleCreate} onCancel={() => setShowForm(false)} />
      )}

      <div className="filter-bar">
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All statuses</option>
          <option value="applied">Applied</option>
          <option value="oa">OA</option>
          <option value="interview">Interview</option>
          <option value="offer">Offer</option>
          <option value="rejected">Rejected</option>
          <option value="ghosted">Ghosted</option>
          <option value="withdrawn">Withdrawn</option>
        </select>
        <label className="checkbox-label">
          <input type="checkbox" checked={overdueOnly} onChange={(e) => setOverdueOnly(e.target.checked)} />
          Overdue only
        </label>
      </div>

      {error && <p className="error-text">{error}</p>}
      {loading ? (
        <p className="muted">Loading...</p>
      ) : applications.length === 0 ? (
        <p className="muted">No applications yet. Add your first one above.</p>
      ) : (
        <div className="app-list">
          {applications.map((a) => (
            <ApplicationCard
              key={a.id}
              application={a}
              onStatusChange={handleStatusChange}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}
    </div>
  );
}
