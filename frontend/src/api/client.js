const TOKEN_KEY = "job_tracker_token";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

async function request(path, { method = "GET", body } = {}) {
  const headers = { "Content-Type": "application/json" };
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`/api${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    throw new Error(data.error || `Request failed with status ${res.status}`);
  }
  return data;
}

export const api = {
  register: (email, password) =>
    request("/auth/register", { method: "POST", body: { email, password } }),
  login: (email, password) =>
    request("/auth/login", { method: "POST", body: { email, password } }),

  listApplications: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/applications${qs ? `?${qs}` : ""}`);
  },
  createApplication: (payload) =>
    request("/applications", { method: "POST", body: payload }),
  updateApplication: (id, payload) =>
    request(`/applications/${id}`, { method: "PATCH", body: payload }),
  deleteApplication: (id) =>
    request(`/applications/${id}`, { method: "DELETE" }),
  applicationHistory: (id) => request(`/applications/${id}/history`),

  analyticsOverview: () => request("/analytics/overview"),
};
