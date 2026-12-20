const DIFFICULTY_STEPS = [
  { key: "beginner", level: "Beginner", detail: "Good first issues and smaller, well-scoped changes." },
  { key: "intermediate", level: "Intermediate", detail: "Moderate changes across a few files or APIs." },
  { key: "advanced", level: "Advanced", detail: "Deeper architectural or performance work." },
  { key: "unknown", level: "Unrated", detail: "Difficulty could not be estimated yet." },
];

const DIFFICULTY_RANK = {
  beginner: 0,
  intermediate: 1,
  unknown: 2,
  advanced: 3,
};

function normalizeDifficulty(value) {
  const normalized = (value || "").toLowerCase();
  if (["beginner", "intermediate", "advanced"].includes(normalized)) {
    return normalized;
  }
  return "unknown";
}

function getEffortLabel(issue) {
  const effort = (issue?.difficulty_analysis?.estimated_effort || "").trim();
  if (!effort) return "Unknown";
  return effort.length > 36 ? `${effort.slice(0, 36).trim()}…` : effort;
}

function getAvailabilityLabel(status) {
  switch (status) {
    case "likely_available":
      return "Likely available";
    case "potentially_claimed":
      return "Potentially claimed";
    case "unavailable":
      return "Unavailable";
    default:
      return "Unverified";
  }
}

function pickBestIssue(issues, contributionLadder) {
  if (!issues.length) return null;

  const firstStage =
    contributionLadder?.status === "success"
      ? contributionLadder.stages?.[0]
      : null;

  if (firstStage) {
    const stageIssue = issues.find(
      (item) => String(item.id) === String(firstStage.issue_id)
    );
    if (stageIssue) return stageIssue;
  }

  // Prefer: likely_available -> easiest difficulty -> highest recommendation_score
  const ranked = [...issues].sort((a, b) => {
    const aAvail = a.availability?.status === "likely_available" ? 1 : 0;
    const bAvail = b.availability?.status === "likely_available" ? 1 : 0;
    if (aAvail !== bAvail) return bAvail - aAvail;

    const aRank =
      DIFFICULTY_RANK[normalizeDifficulty(a.difficulty_analysis?.difficulty)] ?? 2;
    const bRank =
      DIFFICULTY_RANK[normalizeDifficulty(b.difficulty_analysis?.difficulty)] ?? 2;
    if (aRank !== bRank) return aRank - bRank;

    return (b.recommendation_score || 0) - (a.recommendation_score || 0);
  });

  return ranked[0];
}

function RecommendationCard({
  issue,
  onSelect,
  isPriority = false,
  ladderStage = null,
}) {
  const difficultyKey = normalizeDifficulty(issue.difficulty_analysis?.difficulty);
  const difficultyLabel =
    DIFFICULTY_STEPS.find((step) => step.key === difficultyKey)?.level || "Unrated";
  const effortLabel = getEffortLabel(issue);
  const matchedSkills = issue.matched_skills || [];
  const availabilityStatus = issue.availability?.status;

  return (
    <button
      className={`recommendation-card clickable ${isPriority ? "priority-card" : ""}`}
      type="button"
      onClick={() => onSelect(issue)}
    >
      <span className="card-kicker">
        {isPriority
          ? "BEST ISSUE TO START WITH"
          : ladderStage
            ? `LADDER STAGE ${String(ladderStage.stage).padStart(2, "0")}`
            : "LIVE GITHUB ISSUE"}
      </span>
      <strong>{issue.title}</strong>
      <span className="recommendation-repo">
        {issue.repository || issue.repo || "Unknown repository"}
      </span>
      <p>
        {ladderStage?.reason ||
          (issue.body || issue.description || "No description provided.").slice(0, 180)}
      </p>
      <span className="result-tags">
        <span>{difficultyLabel}</span>
        <span>{effortLabel}</span>
        <span>{getAvailabilityLabel(availabilityStatus)}</span>
        {matchedSkills.slice(0, 2).map((skill) => (
          <span key={skill}>{skill}</span>
        ))}
      </span>
      <span className="card-action">
        View coaching plan <b aria-hidden="true">→</b>
      </span>
    </button>
  );
}

export default function RecommendationDashboard({
  issues = [],
  contributionLadder = null,
  goal,
  username,
  languages,
  skills,
  selectedLevel,
  setSelectedLevel,
  selectedLanguage,
  setSelectedLanguage,
  selectedEffort,
  setSelectedEffort,
  onSelect,
  onGoToFindIssues,
}) {
  const hasLiveData = issues.length > 0;

  const languagesInData = [
    ...new Set(issues.flatMap((issue) => issue.matched_skills || [])),
  ];
  const effortsInData = [
    ...new Set(issues.map((issue) => getEffortLabel(issue)).filter(Boolean)),
  ];

  const userLanguagesLower = new Set(languages.map((lang) => lang.toLowerCase()));

  const filtered = issues.filter((issue) => {
    const issueLevel =
      DIFFICULTY_STEPS.find(
        (step) => step.key === normalizeDifficulty(issue.difficulty_analysis?.difficulty)
      )?.level || "Unrated";

    const issueSkills = (issue.matched_skills || []).map((s) => s.toLowerCase());
    const issueEffort = getEffortLabel(issue);

    const matchesLevel =
      selectedLevel === "All levels" || issueLevel === selectedLevel;

    const matchesLanguage =
      selectedLanguage === "All languages" ||
      (selectedLanguage === "Your languages"
        ? !languages.length ||
          issueSkills.some((skill) => userLanguagesLower.has(skill))
        : issueSkills.includes(selectedLanguage.toLowerCase()));

    const matchesEffort =
      selectedEffort === "Any effort" || issueEffort === selectedEffort;

    return matchesLevel && matchesLanguage && matchesEffort;
  });

  const bestIssue = pickBestIssue(filtered, contributionLadder);

  const stageByIssueId = new Map();
  if (contributionLadder?.status === "success") {
    for (const stage of contributionLadder.stages || []) {
      stageByIssueId.set(String(stage.issue_id), stage);
    }
  }

  return (
    <section className="recommendation-panel" aria-labelledby="dashboard-heading">
      <div className="recommendation-title">
        <div>
          <div className="eyebrow">
            <span /> CONTRIBUTION DASHBOARD
          </div>
          <h2 id="dashboard-heading">
            {hasLiveData ? "Your live contribution path" : "A good place to begin"}
          </h2>
          <p>
            {hasLiveData
              ? "Ranked from your discovered GitHub issues, availability checks, and AI difficulty analysis."
              : "Discover issues in Find Issues to populate your priority pick and difficulty ladder."}
          </p>
        </div>
        <span className="preview-pill">{hasLiveData ? "LIVE DATA" : "NO RESULTS YET"}</span>
      </div>

      <div className="recommendation-summary">
        <div>
          <span>YOUR GOAL</span>
          <strong>{goal || "Choose a goal to get started"}</strong>
        </div>
        <div>
          <span>PROFILE LABEL</span>
          <strong>{username ? `@${username}` : "No username added"}</strong>
        </div>
        <div>
          <span>LANGUAGES & SKILLS</span>
          <strong>
            {[...languages, ...skills].length
              ? [...languages, ...skills].join(", ")
              : "Select preferences"}
          </strong>
        </div>
      </div>

      {!hasLiveData ? (
        <div className="empty-state">
          <p>
            No live issues discovered yet. Run a search to see your best starting issue
            and difficulty ladder here.
          </p>
          {onGoToFindIssues && (
            <button
              className="primary-button"
              type="button"
              onClick={onGoToFindIssues}
            >
              Find live issues <span>→</span>
            </button>
          )}
        </div>
      ) : (
        <>
          <div
            className="dashboard-filters"
            aria-label="Filter recommendations"
            style={{ marginBottom: 24 }}
          >
            <label>
              Difficulty
              <select
                value={selectedLevel}
                onChange={(event) => setSelectedLevel(event.target.value)}
              >
                <option>All levels</option>
                {DIFFICULTY_STEPS.map((step) => (
                  <option key={step.key}>{step.level}</option>
                ))}
              </select>
            </label>

            <label>
              Language / Skill
              <select
                value={selectedLanguage}
                onChange={(event) => setSelectedLanguage(event.target.value)}
              >
                <option>Your languages</option>
                <option>All languages</option>
                {languagesInData.map((language) => (
                  <option key={language}>{language}</option>
                ))}
              </select>
            </label>

            <label>
              Estimated effort
              <select
                value={selectedEffort}
                onChange={(event) => setSelectedEffort(event.target.value)}
              >
                <option>Any effort</option>
                {effortsInData.map((effort) => (
                  <option key={effort}>{effort}</option>
                ))}
              </select>
            </label>
          </div>

          {bestIssue && (
            <div className="priority-section" style={{ marginBottom: 24 }}>
              <RecommendationCard
                issue={bestIssue}
                onSelect={onSelect}
                isPriority
                ladderStage={stageByIssueId.get(String(bestIssue.id)) || null}
              />
            </div>
          )}

          <div className="difficulty-heading">
            <div>
              <h3>Your difficulty ladder</h3>
              <p>Build momentum one contribution at a time.</p>
            </div>
            <span>{filtered.length} matching live issues</span>
          </div>

          <div className="difficulty-ladder">
            {DIFFICULTY_STEPS.map((step, index) => {
              const levelIssues = filtered.filter(
                (issue) =>
                  normalizeDifficulty(issue.difficulty_analysis?.difficulty) === step.key
              );
              if (step.key === "unknown" && levelIssues.length === 0) return null;

              return (
                <section
                  className={`ladder-step ${index === 0 ? "active" : ""}`}
                  key={step.key}
                  aria-labelledby={`ladder-${step.key}`}
                >
                  <div className="ladder-step-heading">
                    <span className="ladder-number">0{index + 1}</span>
                    <div>
                      <strong id={`ladder-${step.key}`}>{step.level}</strong>
                      <span>{step.detail}</span>
                    </div>
                    <span className="ladder-count">{levelIssues.length}</span>
                  </div>
                  {levelIssues.length ? (
                    <div className="ladder-issues">
                      {levelIssues.map((issue) => (
                        <RecommendationCard
                          issue={issue}
                          key={issue.id}
                          onSelect={onSelect}
                          ladderStage={stageByIssueId.get(String(issue.id)) || null}
                        />
                      ))}
                    </div>
                  ) : (
                    <p className="level-empty">
                      No live issues match these filters at this level.
                    </p>
                  )}
                </section>
              );
            })}
          </div>

          {filtered.length === 0 && (
            <div className="empty-state">
              No live issues match all selected filters. Try a different difficulty,
              language, or effort.
            </div>
          )}
        </>
      )}
    </section>
  );
}
