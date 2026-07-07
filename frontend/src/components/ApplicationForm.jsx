import { useState } from "react";

const SOURCES = ["referral", "linkedin", "careers_page", "cold_email", "job_board", "other"];

export default function ApplicationForm({ onSubmit, onCancel }) {
  const [form, setForm] = useState({
    company: "",
    role: "",
    job_url: "",
    source: "linkedin",
    salary_range: "",
    applied_date: new Date().toISOString().slice(0, 10),
    notes: "",
  });
  const [submitting, setSubmitting] = useState(false);

  function update(field, value) {
    setForm((f) => ({ ...f, [field]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onSubmit(form);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="application-form" onSubmit={handleSubmit}>
      <div className="form-row">
        <div>
          <label>Company *</label>
          <input value={form.company} onChange={(e) => update("company", e.target.value)} required />
        </div>
        <div>
          <label>Role *</label>
          <input value={form.role} onChange={(e) => update("role", e.target.value)} required />
        </div>
      </div>

      <div className="form-row">
        <div>
          <label>Applied date</label>
          <input type="date" value={form.applied_date} onChange={(e) => update("applied_date", e.target.value)} />
        </div>
        <div>
          <label>Source</label>
          <select value={form.source} onChange={(e) => update("source", e.target.value)}>
            {SOURCES.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="form-row">
        <div>
          <label>Job URL</label>
          <input value={form.job_url} onChange={(e) => update("job_url", e.target.value)} placeholder="https://..." />
        </div>
        <div>
          <label>Salary range</label>
          <input value={form.salary_range} onChange={(e) => update("salary_range", e.target.value)} placeholder="e.g. 8-12 LPA" />
        </div>
      </div>

      <label>Notes</label>
      <textarea value={form.notes} onChange={(e) => update("notes", e.target.value)} rows={2} />

      <div className="form-actions">
        <button type="button" className="btn-secondary" onClick={onCancel}>Cancel</button>
        <button type="submit" disabled={submitting}>
          {submitting ? "Saving..." : "Add application"}
        </button>
      </div>
    </form>
  );
}
