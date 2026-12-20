const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function getJson(path, params) {
  const query = new URLSearchParams(params);
  const response = await fetch(`${API_BASE_URL}${path}?${query.toString()}`);
  let data;
  try {
    data = await response.json();
  } catch {
    data = null;
  }
  if (!response.ok) {
    const detail = typeof data?.detail === "string" ? data.detail : `Request failed (${response.status})`;
    throw new Error(detail);
  }
  if (!data || typeof data !== "object") throw new Error("The service returned an unreadable response.");
  return data;
}

export async function fetchIssues({ languages, interest }) {
  const data = await getJson("/api/issues", { languages, interest, limit: "10" });
  if (!Array.isArray(data.issues)) throw new Error("The issue response is missing its issues list.");
  return {
    count: data.count,
    issues: data.issues.map((issue) => ({
      ...issue,
      language: issue.language || "Language not provided",
      label: issue.labels?.[0] || "open issue",
    })),
  };
}

export async function fetchProjects(idea) {
  const data = await getJson("/api/projects", { idea, limit: "10" });
  if (!Array.isArray(data.projects)) throw new Error("The project response is missing its projects list.");
  return data;
}

export async function fetchCodebase(url) {
  return getJson("/api/codebase", { url });
}
