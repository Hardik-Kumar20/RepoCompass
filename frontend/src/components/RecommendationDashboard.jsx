import { difficultySteps } from "../data/previewRecommendations";

function RecommendationCard({ issue, onSelect }) {
  return (
    <button className="recommendation-card clickable" type="button" onClick={() => onSelect(issue)}>
      <span className="card-kicker">SUGGESTED CONTRIBUTION</span>
      <strong>{issue.title}</strong>
      <span className="recommendation-repo">{issue.repo}</span>
      <p>{issue.description}</p>
      <span className="result-tags"><span>{issue.level}</span><span>{issue.time}</span><span>{issue.language}</span></span>
      <span className="card-action">View coaching plan <b aria-hidden="true">→</b></span>
    </button>
  );
}

export default function RecommendationDashboard({ issues, goal, username, languages, skills, selectedLevel, setSelectedLevel, selectedLanguage, setSelectedLanguage, selectedEffort, setSelectedEffort, onSelect }) {
  const filtered = issues.filter((issue) =>
    (selectedLevel === "All levels" || issue.level === selectedLevel)
    && (selectedLanguage === "All languages"
      || (selectedLanguage === "Your languages" ? (!languages.length || languages.includes(issue.language)) : issue.language === selectedLanguage))
    && (selectedEffort === "Any effort" || issue.effort === selectedEffort)
  );
  const languagesInData = [...new Set(issues.map((issue) => issue.language))];

  return (
    <section className="recommendation-panel" aria-labelledby="dashboard-heading">
      <div className="recommendation-title"><div><div className="eyebrow"><span /> CONTRIBUTION DASHBOARD</div><h2 id="dashboard-heading">A good place to begin</h2><p>These sample recommendations adapt to your selections. They are not live AI results.</p></div><span className="preview-pill">MOCK DATA</span></div>
      <div className="recommendation-summary">
        <div><span>YOUR GOAL</span><strong>{goal || "Choose a goal to get started"}</strong></div>
        <div><span>PROFILE LABEL</span><strong>{username ? `@${username}` : "No username added"}</strong></div>
        <div><span>LANGUAGES & SKILLS</span><strong>{[...languages, ...skills].length ? [...languages, ...skills].join(", ") : "Select preferences"}</strong></div>
      </div>
      <div className="difficulty-heading"><div><h3>Your difficulty ladder</h3><p>Build momentum one contribution at a time.</p></div><span>{filtered.length} matching previews</span></div>
      <div className="dashboard-filters" aria-label="Filter recommendations">
        <label>Difficulty<select value={selectedLevel} onChange={(event) => setSelectedLevel(event.target.value)}><option>All levels</option>{difficultySteps.map((step) => <option key={step.level}>{step.level}</option>)}</select></label>
        <label>Language<select value={selectedLanguage} onChange={(event) => setSelectedLanguage(event.target.value)}><option>Your languages</option><option>All languages</option>{languagesInData.map((language) => <option key={language}>{language}</option>)}</select></label>
        <label>Estimated effort<select value={selectedEffort} onChange={(event) => setSelectedEffort(event.target.value)}><option>Any effort</option><option>Short</option><option>Medium</option><option>Long</option></select></label>
      </div>
      <div className="difficulty-ladder">
        {difficultySteps.map((step, index) => {
          const levelIssues = filtered.filter((issue) => issue.level === step.level);
          return <section className={`ladder-step ${index === 0 ? "active" : ""}`} key={step.level} aria-labelledby={`ladder-${step.level}`}>
            <div className="ladder-step-heading"><span className="ladder-number">0{index + 1}</span><div><strong id={`ladder-${step.level}`}>{step.level}</strong><span>{step.detail}</span></div><span className="ladder-count">{levelIssues.length}</span></div>
            {levelIssues.length ? <div className="ladder-issues">{levelIssues.map((issue) => <RecommendationCard issue={issue} key={issue.id} onSelect={onSelect} />)}</div> : <p className="level-empty">No preview issues match these filters at this level.</p>}
          </section>;
        })}
      </div>
      {filtered.length === 0 && <div className="empty-state">No recommendations match all selected filters. Try a different difficulty, language, or effort.</div>}
    </section>
  );
}
