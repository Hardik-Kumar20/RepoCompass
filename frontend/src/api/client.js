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


async function postJson(path, body) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  let data;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const detail =
      typeof data?.detail === "string"
        ? data.detail
        : `Request failed (${response.status})`;

    throw new Error(detail);
  }

  if (!data || typeof data !== "object") {
    throw new Error("The service returned an unreadable response.");
  }

  return data;
}

export async function fetchIssues({
  languages = [],
  github_detected_technologies = [],
  self_reported_skills = [],
}) {
  const data = await postJson("/api/issues/discover", {
    languages,
    github_detected_technologies,
    self_reported_skills,
  });

  if (!Array.isArray(data.issues)) {
    throw new Error("The issue response is missing its issues list.");
  }

  return {
    count: data.total_issues ?? data.issues.length,
    issues: data.issues.map((issue) => ({
      ...issue,
      repo: issue.repository || "Unknown repository",
      description: issue.body || "No issue description provided.",
      language: issue.matched_skills?.join(", ") || "Relevant issue",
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


export async function fetchProfile(username, manualSkills = []) {
  if (!username.trim()) {
    throw new Error("Enter a GitHub username.");
  }

  return postJson(
    `/api/profile/${encodeURIComponent(username.trim())}`,
    {
      manual_skills: manualSkills,
    }
  );
}


export async function fetchLadder(developerProfile, issues) {
  return postJson("/api/ladder/generate", {
    developer_profile: developerProfile,
    issues,
  });
}

export async function fetchCoach(developerProfile, issue) {
  return postJson("/api/coach/generate", {
    developer_profile: developerProfile,
    issue,
  });
}