const COLORS = {
  applied: "#6b7280",
  oa: "#2563eb",
  interview: "#d97706",
  offer: "#16a34a",
  rejected: "#dc2626",
  ghosted: "#9333ea",
  withdrawn: "#78716c",
};

export default function StatusBadge({ status }) {
  const color = COLORS[status] || "#6b7280";
  return (
    <span className="status-badge" style={{ backgroundColor: `${color}22`, color }}>
      {status}
    </span>
  );
}
