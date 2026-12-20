
function ContributionPlanDialog({
  issue,
  guideResult,
  isLoading,
  error,
  onGenerate,
  onClose,
}) {
  if (!issue) return null;

  const guide = guideResult?.guide;

  return (
    <div
      className="plan-backdrop"
      role="presentation"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section
        className="plan-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="plan-title"
      >
        <button
          className="dialog-close"
          type="button"
          onClick={onClose}
          aria-label="Close contribution guide"
        >
          ×
        </button>

        <span className="preview-pill">AI IMPLEMENTATION COACH</span>
        <span className="recommendation-repo">
          {issue.repository || issue.repo}
        </span>

        <h2 id="plan-title">{issue.title}</h2>

        <p className="dialog-description">
          {issue.body || issue.description || "No issue description available."}
        </p>

        {!guide && !isLoading && (
          <div className="coach-generate-section">
            <p>
              Get a personalized implementation guide for this issue,
              including repository setup, files to investigate, testing,
              and pull request guidance.
            </p>

            <button
              className="primary-button"
              type="button"
              onClick={onGenerate}
              disabled={isLoading}
            >
              Generate implementation guide <span>→</span>
            </button>
          </div>
        )}

        {isLoading && (
          <div className="coach-loading" role="status">
            <h3>Building your implementation guide...</h3>
            <p>
              Analyzing the issue and available repository documentation.
              This may take a little while.
            </p>
          </div>
        )}

        {error && (
          <div className="notice" role="alert">
            {error}
          </div>
        )}

        {guide && (
          <>
            <div className="coach-first-action">
              <span className="section-caption">YOUR FIRST ACTION</span>
              <p>{guide.first_action}</p>
            </div>

            <div className="coach-detail-block">
              <h3>Understanding the issue</h3>
              <p>{guide.issue_understanding?.problem}</p>
              <h4>Expected outcome</h4>
              <p>{guide.issue_understanding?.expected_outcome}</p>
            </div>

            <CoachList
              title="Contribution prerequisites"
              items={guide.contribution_prerequisites}
            />

            <CoachList
              title="Repository setup"
              items={guide.repository_setup}
              numbered
            />

            <CoachList
              title="Local development setup"
              items={guide.local_development_setup}
              numbered
            />

            <div className="coach-detail-block">
              <h3>Files to investigate</h3>

              {guide.files_to_investigate?.length ? (
                <ul>
                  {guide.files_to_investigate.map((file, index) => (
                    <li key={`${file.path}-${index}`}>
                      <code>{file.path}</code>
                      <p>{file.reason}</p>
                      <span className="verification-label">
                        {file.verified ? "Verified in repository" : "Suggested — verify before use"}
                      </span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p>No files were identified.</p>
              )}
            </div>

            <CoachList
              title="Implementation plan"
              items={guide.implementation_plan}
              numbered
            />

            <CoachList
              title="Testing strategy"
              items={guide.testing_strategy}
              numbered
            />

            <CoachList
              title="Pull request guidance"
              items={guide.pull_request_guidance}
              numbered
            />

            <CoachList
              title="Potential risks"
              items={guide.potential_risks}
            />

            <CoachList
              title="Verification notes"
              items={guide.verification_notes}
            />

            {guideResult.documentation_files?.length > 0 && (
              <CoachList
                title="Repository documentation analyzed"
                items={guideResult.documentation_files}
                code
              />
            )}
          </>
        )}

        <a
          className="primary-button"
          href={issue.url}
          target="_blank"
          rel="noreferrer"
        >
          Open GitHub issue <span>→</span>
        </a>
      </section>
    </div>
  );
}

function CoachList({ title, items = [], numbered = false, code = false }) {
  if (!Array.isArray(items) || items.length === 0) return null;

  const List = numbered ? "ol" : "ul";

  return (
    <div className="coach-detail-block">
      <h3>{title}</h3>
      <List>
        {items.map((item, index) => (
          <li key={index}>
            {code ? <code>{item}</code> : item}
          </li>
        ))}
      </List>
    </div>
  );
}

export function CoachCard({ issue, onSelect }) {
  const difficulty =
    issue.difficulty_analysis?.difficulty || "Unknown";

  const skills = issue.matched_skills || [];
  const effort =
    issue.difficulty_analysis?.estimated_effort || "Not estimated";

  return (
    <article className="coach-card">
      <div className="coach-card-top">
        <span className="coach-spark" aria-hidden="true">✳</span>
        <span className={`difficulty-badge ${difficulty.toLowerCase()}`}>
          {difficulty}
        </span>
      </div>

      <span className="recommendation-repo">
        {issue.repository || "Unknown repository"}
      </span>

      <h3>{issue.title}</h3>

      <p>{issue.body || "No issue description provided."}</p>

      <div className="coach-meta">
        <span>◷ {effort}</span>
        <span>{issue.availability?.status || "Unknown availability"}</span>
      </div>

      {skills.length > 0 && (
        <>
          <div className="skill-list-label">Matched skills</div>
          <div className="result-tags">
            {skills.map((skill) => (
              <span key={skill}>{skill}</span>
            ))}
          </div>
        </>
      )}

      <button
        className="plan-button"
        type="button"
        onClick={() => onSelect(issue)}
      >
        Build implementation guide <span aria-hidden="true">→</span>
      </button>
    </article>
  );
}

export default ContributionPlanDialog;
