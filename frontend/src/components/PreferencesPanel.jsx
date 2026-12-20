import { goalOptions, languageOptions, skillOptions } from "../data/previewRecommendations";

function PreferenceChoices({ title, options, selected, onChange, idPrefix }) {
  function toggle(option) {
    onChange(selected.includes(option)
      ? selected.filter((value) => value !== option)
      : [...selected, option]);
  }

  return (
    <fieldset className="preference-fieldset">
      <legend>{title}</legend>
      <div className="preference-options">
        {options.map((option) => (
          <label className={`preference-chip ${selected.includes(option) ? "selected" : ""}`} key={option} htmlFor={`${idPrefix}-${option}`}>
            <input id={`${idPrefix}-${option}`} type="checkbox" checked={selected.includes(option)} onChange={() => toggle(option)} />
            <span>{option}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default function PreferencesPanel({ username, setUsername, usernameError, goal, setGoal, languages, setLanguages, skills, setSkills, onFetchProfile, profileData, isProfileLoading, profileNotice }) {
  return (
    <section className="profile-goal-panel" aria-label="Contribution preferences">
      <div className="profile-goal-copy">
        <span className="section-caption">MAKE IT YOURS</span>
        <h2>Your next contribution, on your terms.</h2>
        <p> Connect your GitHub profile to discover your actual skills and repositories.</p>
      </div>
      <div className="preference-fields">
        <label className="preference-label" htmlFor="github-username">GitHub username <span className="optional-label">optional</span></label>
        <div className={`handle-input ${usernameError ? "invalid" : ""}`}><span aria-hidden="true">@</span><input id="github-username" value={username} onChange={(event) => setUsername(event.target.value.replace(/^@/, ""))} placeholder="octocat" autoComplete="username" aria-invalid={Boolean(usernameError)} aria-describedby={usernameError ? "username-error" : "username-note"} /></div>
        {usernameError ? <small className="field-error" id="username-error">{usernameError}</small> : <small className="field-help" id="username-note">Connect your GitHub account to analyze your public repositories and detect your skills.</small>}
        <button
  type="button"
  className="primary-button"
  onClick={onFetchProfile}
  disabled={isProfileLoading}
>
  {isProfileLoading ? "Fetching profile..." : "Connect GitHub profile"}
  <span aria-hidden="true">→</span>
</button>

{profileNotice && (
  <p className="field-help" role="status">
    {profileNotice}
  </p>
)}

{profileData?.skills && (
  <div className="profile-result-card">
    <h3>GitHub skill analysis</h3>

    <p>
      Repositories analyzed:{" "}
      <strong>{profileData.skills.repository_count ?? profileData.repositories?.length ?? 0}</strong>
    </p>

    <div>
      <strong>Languages detected</strong>
      <div className="preference-options">
        {(profileData.skills.languages || []).map((language) => (
          <span className="preference-chip selected" key={language}>
            {language}
          </span>
        ))}
      </div>
    </div>

    <div>
      <strong>Technologies detected</strong>
      <div className="preference-options">
        {(profileData.skills.github_detected_technologies || []).map((technology) => (
          <span className="preference-chip selected" key={technology}>
            {technology}
          </span>
        ))}
      </div>
    </div>
  </div>
)}
      </div>
      <div className="preference-fields">
        <label className="preference-label" htmlFor="contribution-goal">Contribution goal</label>
        <select id="contribution-goal" value={goal} onChange={(event) => setGoal(event.target.value)}>
          <option value="">Choose a goal</option>
          {goalOptions.map((option) => <option key={option}>{option}</option>)}
        </select>
      </div>
      <PreferenceChoices title="Languages" options={languageOptions} selected={languages} onChange={setLanguages} idPrefix="language" />
      <PreferenceChoices title="Skills and interests" options={skillOptions} selected={skills} onChange={setSkills} idPrefix="skill" />
      {languages.length === 0 && <p className="preference-hint">Select at least one language to personalize the preview. You can choose one in Find Issues before searching.</p>}
    </section>
  );
}
