
import { useEffect, useState } from "react";
import "./App.css";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { fetchCodebase, fetchIssues, fetchProjects } from "./api/client";
import PreferencesPanel from "./components/PreferencesPanel";
import RecommendationDashboard from "./components/RecommendationDashboard";
import ContributionPlanDialog, { CoachCard } from "./components/IssueCoach";
import { previewRecommendations } from "./data/previewRecommendations";

function App() {
  const [page, setPage] = useState("Overview");
  const [languages, setLanguages] = useState(["JavaScript", "Python"]);
  const [skills, setSkills] = useState(["Frontend", "Backend"]);
  const [interest, setInterest] = useState("Backend development");
  const [idea, setIdea] = useState("");
  const [repoUrl, setRepoUrl] = useState("");
  const [codebase, setCodebase] = useState(null);
  const [results, setResults] = useState([]);
  const [searched, setSearched] = useState(false);
  const [notice, setNotice] = useState("");
  const [githubUsername, setGithubUsername] = useState("");
  const [contributionGoal, setContributionGoal] = useState("");
  const [selectedPlan, setSelectedPlan] = useState(null);
  const [usernameError, setUsernameError] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [selectedLevel, setSelectedLevel] = useState("All levels");
  const [selectedLanguage, setSelectedLanguage] = useState("Your languages");
  const [selectedEffort, setSelectedEffort] = useState("Any effort");

  useEffect(() => {
    if (!selectedPlan) return undefined;
    function closeOnEscape(event) {
      if (event.key === "Escape") setSelectedPlan(null);
    }
    window.addEventListener("keydown", closeOnEscape);
    return () => window.removeEventListener("keydown", closeOnEscape);
  }, [selectedPlan]);

  function navigate(nextPage) {
    setPage(nextPage);
    setResults([]);
    setSearched(false);
    setNotice("");
    setIsLoading(false);
  }


  async function findIssues(event) {
    event.preventDefault();
    if (!languages.length) {
      setResults([]);
      setNotice("Select at least one programming language before searching.");
      setSearched(true);
      setIsLoading(false);
      return;
    }
    setSearched(false);
    setResults([]);
    setIsLoading(true);
    setNotice("Searching GitHub for matching issues…");
  
    try {
      const data = await fetchIssues({ languages: languages.join(", "), interest });
      setResults(data.issues);
      setSearched(true);
      setNotice(`Successfully fetched ${data.count ?? data.issues.length} issues from GitHub.`);
    } catch (error) {
      setSearched(true);
      setNotice(`Could not fetch issues: ${error.message}. Check the API URL and try again.`);
    } finally {
      setIsLoading(false);
    }
  }
  

  
async function findProjects(event) {
  event.preventDefault();
  if (!idea.trim()) {
    setResults([]);
    setSearched(true);
    setNotice("Describe your project idea before searching.");
    setIsLoading(false);
    return;
  }
  setSearched(false);
  setResults([]);
  setIsLoading(true);
  setNotice("Searching GitHub repositories…");

  try {
    const data = await fetchProjects(idea.trim());

    setResults(data.projects);
    setSearched(true);
    setNotice(`Successfully fetched ${data.count ?? data.projects.length} repositories from GitHub.`);
  } catch (error) {
    setSearched(true);
    setNotice(`Could not fetch projects: ${error.message}`);
  } finally {
    setIsLoading(false);
  }
}


  
async function exploreRepo(event) {
  event.preventDefault();
  setCodebase(null);
  const validGitHubUrl = /^https?:\/\/github\.com\/[^/]+\/[^/]+\/?$/i.test(repoUrl.trim());
  if (!validGitHubUrl) {
    setSearched(true);
    setNotice("Enter a GitHub repository URL in the form github.com/owner/repository.");
    setIsLoading(false);
    return;
  }
  setSearched(false);
  setIsLoading(true);
  setNotice("Loading repository README and file tree…");

  try {
    const data = await fetchCodebase(repoUrl.trim());
    setCodebase(data);
    setSearched(true);
    setNotice("Repository loaded successfully.");
  } catch (error) {
    setSearched(true);
    setNotice(`Could not load repository: ${error.message}`);
  } finally {
    setIsLoading(false);
  }
}


  const navItems = [
    { name: "Overview", icon: "⌂" },
    { name: "Find Issues", icon: "⌕" },
    { name: "Similar Projects", icon: "◇" },
    { name: "Codebase Guide", icon: "▤" },
  ];

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#home" onClick={() => navigate("Overview")}>
          <span className="brand-mark">R</span>
          <span>Repo<span className="brand-light">Compass</span></span>
        </a>

        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {navItems.map((item) => (
            <button
              key={item.name}
              className={`nav-item ${page === item.name ? "active" : ""}`}
              onClick={() => navigate(item.name)}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.name}
              {item.name === "Find Issues" && (
                <span className="nav-count">01</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="github-note">
            <span className="github-symbol">⌘</span>
            <div>
              <strong>Built for open source</strong>
              <p>Find your next contribution.</p>
            </div>
          </div>
          <div className="profile">
            <div className="avatar">RC</div>
            <div className="profile-text">
              <strong>Developer workspace</strong>
              <span>Local preview</span>
            </div>
            <span className="profile-dots">···</span>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> <strong>{page}</strong>
          </div>
          <div className="topbar-right">
            <span className="status-dot" />
            <span>Prototype mode</span>
            <div className="top-avatar">D</div>
          </div>
        </header>

        <div className="page-content">
          {page === "Overview" && (
            <>
              <section className="welcome-row">
                <div>
                  <div className="eyebrow"><span /> YOUR OPEN-SOURCE COMPANION</div>
                  <h1>Find your place in <span>open source.</span></h1>
                  <p className="page-subtitle">
                    Discover projects that match your skills, find issues worth
                    solving, and understand codebases faster.
                  </p>
                </div>
                <div className="hero-art" aria-hidden="true">
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />
                  <div className="hero-core">R<span>↗</span></div>
                  <div className="float-chip chip-one">{"{ }"}</div>
                  <div className="float-chip chip-two">⌘</div>
                  <div className="float-chip chip-three">✳</div>
                </div>
              </section>

              <PreferencesPanel username={githubUsername} setUsername={(value) => { setGithubUsername(value); setUsernameError(value && !/^[a-z\d](?:[a-z\d-]{0,37}[a-z\d])?$/i.test(value) ? "Use a valid GitHub username (letters, numbers, and hyphens)." : ""); }} usernameError={usernameError} goal={contributionGoal} setGoal={setContributionGoal} languages={languages} setLanguages={setLanguages} skills={skills} setSkills={setSkills} />
              <RecommendationDashboard issues={previewRecommendations} goal={contributionGoal} username={githubUsername} languages={languages} skills={skills} selectedLevel={selectedLevel} setSelectedLevel={setSelectedLevel} selectedLanguage={selectedLanguage} setSelectedLanguage={setSelectedLanguage} selectedEffort={selectedEffort} setSelectedEffort={setSelectedEffort} onSelect={setSelectedPlan} />

              <section className="stats-grid">
                <div className="stat-card">
                  <div className="stat-top"><span>Discovery tools</span><span className="stat-icon purple">⌕</span></div>
                  <div className="stat-number">03</div>
                  <p>One workspace, three ways to explore</p>
                </div>
                <div className="stat-card">
                  <div className="stat-top"><span>Skill matching</span><span className="stat-icon green">⌁</span></div>
                  <div className="stat-number">01 <small>step</small></div>
                  <p>Start with the languages you know</p>
                </div>
                <div className="stat-card">
                  <div className="stat-top"><span>Getting started</span><span className="stat-icon orange">↗</span></div>
                  <div className="stat-number">∞</div>
                  <p>Open-source projects to explore</p>
                </div>
              </section>

              <div className="section-heading">
                <div>
                  <h2>Where do you want to start?</h2>
                  <p>Choose a tool and start exploring.</p>
                </div>
                <span className="section-caption">YOUR TOOLKIT</span>
              </div>

              <section className="tools-grid">
                <button className="tool-card" onClick={() => navigate("Find Issues")}>
                  <div className="tool-icon issue-icon">⌕</div>
                  <span className="tool-tag">CONTRIBUTE</span>
                  <h3>Find Issues</h3>
                  <p>Discover open-source issues based on your skills and interests.</p>
                  <span className="tool-link">Explore issues <b>↗</b></span>
                  <span className="tool-decoration">01</span>
                </button>
                <button className="tool-card" onClick={() => navigate("Similar Projects")}>
                  <div className="tool-icon project-icon">◇</div>
                  <span className="tool-tag">DISCOVER</span>
                  <h3>Similar Projects</h3>
                  <p>Turn a product idea into a starting point for GitHub discovery.</p>
                  <span className="tool-link">Find projects <b>↗</b></span>
                  <span className="tool-decoration">02</span>
                </button>
                <button className="tool-card" onClick={() => navigate("Codebase Guide")}>
                  <div className="tool-icon guide-icon">▤</div>
                  <span className="tool-tag">UNDERSTAND</span>
                  <h3>Codebase Guide</h3>
                  <p>Start exploring a repository's documentation and structure.</p>
                  <span className="tool-link">Explore a codebase <b>↗</b></span>
                  <span className="tool-decoration">03</span>
                </button>
              </section>

              <section className="bottom-banner">
                <div className="banner-symbol">✳</div>
                <div>
                  <h3>Your next contribution starts here.</h3>
                  <p>Tell RepoCompass what you know. We'll help you find where to begin.</p>
                </div>
                <button className="primary-button" onClick={() => navigate("Find Issues")}>
                  Get started <span>→</span>
                </button>
              </section>
            </>
          )}

          {page === "Find Issues" && (
            <section className="feature-page">
              <div className="eyebrow"><span /> CONTRIBUTION FINDER</div>
              <h1>Find your next <span>contribution.</span></h1>
              <p className="page-subtitle">Tell us what you know and what you'd like to work on.</p>

              <form className="search-panel" onSubmit={findIssues}>
                <span className="form-field-label">Programming languages</span>
                <div className="preference-options issue-language-options">{["JavaScript", "Python", "TypeScript", "Java", "Go", "Rust"].map((language) => <label className={`preference-chip ${languages.includes(language) ? "selected" : ""}`} key={language}><input type="checkbox" checked={languages.includes(language)} onChange={() => setLanguages((current) => current.includes(language) ? current.filter((item) => item !== language) : [...current, language])} /><span>{language}</span></label>)}</div>
                <small>{languages.length ? `${languages.length} language${languages.length === 1 ? "" : "s"} selected.` : "Choose at least one language to search."}</small>
                <label>What are you interested in?</label>
                <input value={interest} onChange={(e) => setInterest(e.target.value)} placeholder="e.g. backend, AI, developer tools" />
                <button className="primary-button" type="submit" disabled={isLoading}>{isLoading ? "Searching…" : "Find matching issues"} <span aria-hidden="true">→</span></button>
              </form>

              {isLoading && <div className="loading-state" role="status"><span className="loading-mark" />Searching live issue results…</div>}
              {searched && <ResultSection notice={notice} results={results} type="issue" />}
              <section className="coach-section">
                <div className="recommendation-title"><div><div className="eyebrow"><span /> AI ISSUE COACH</div><h2>Issues worth your attention</h2><p>Sample coaching content to demonstrate the experience; details are not AI generated.</p></div><span className="preview-pill">MOCK DATA</span></div>
                <div className="coach-grid">{previewRecommendations.map((item) => <CoachCard issue={item} key={item.id} onSelect={setSelectedPlan} />)}</div>
              </section>
            </section>
          )}

          {page === "Similar Projects" && (
            <section className="feature-page">
              <div className="eyebrow"><span /> PROJECT DISCOVERY</div>
              <h1>Ideas lead to <span>great projects.</span></h1>
              <p className="page-subtitle">Describe what you want to build to explore related open-source projects.</p>
              <form className="search-panel" onSubmit={findProjects}>
                <label>Your product idea</label>
                <textarea value={idea} onChange={(e) => setIdea(e.target.value)} placeholder="e.g. A platform that helps developers discover open-source issues matched to their skills..." rows={5} maxLength={1000} required aria-describedby="idea-help" />
                <small id="idea-help">{idea.length}/1000 characters. A few sentences work best.</small>
                <button className="primary-button" type="submit" disabled={isLoading}>{isLoading ? "Searching…" : "Discover projects"} <span aria-hidden="true">→</span></button>
              </form>
              {isLoading && <div className="loading-state" role="status"><span className="loading-mark" />Searching live project results…</div>}
              {searched && <ResultSection notice={notice} results={results} type="project" />}
            </section>
          )}

          {page === "Codebase Guide" && (
            <section className="feature-page">
              <div className="eyebrow"><span /> CODEBASE EXPLORER</div>
              <h1>Make any codebase <span>less confusing.</span></h1>
              <p className="page-subtitle">Start with a public GitHub repository and build your understanding step by step.</p>
              <form className="search-panel" onSubmit={exploreRepo}>
                <label>GitHub repository URL</label>
                <div className="input-with-icon"><span>↗</span><input type="url" value={repoUrl} onChange={(e) => setRepoUrl(e.target.value)} placeholder="https://github.com/owner/repository" required aria-describedby="repo-help" /></div>
                <small id="repo-help">Enter a public GitHub repository URL, such as github.com/owner/repository.</small>
                <div className="guide-checklist">
                  <div><span>01</span><div><strong>Repository overview</strong><p>Identify the project's purpose and technologies.</p></div></div>
                  <div><span>02</span><div><strong>Understand the structure</strong><p>Explore folders and important files.</p></div></div>
                  <div><span>03</span><div><strong>Plan your first steps</strong><p>Know what to read before making a change.</p></div></div>
                </div>
                <button className="primary-button" type="submit" disabled={isLoading}>{isLoading ? "Loading…" : "Explore codebase"} <span aria-hidden="true">→</span></button>
              </form>
              
{notice && <div className={`notice ${isErrorNotice(notice) ? "error" : ""}`} role={isErrorNotice(notice) ? "alert" : "status"}>{notice}</div>}

{codebase && (
  <section className="results-section">
    <div className="results-heading">
      <div>
        <h2>{codebase.name}</h2>
        <p>{codebase.description || "No repository description provided."}</p>
      </div>
      <a
        className="result-open"
        href={codebase.url}
        target="_blank"
        rel="noreferrer"
      >
        ↗
      </a>
    </div>

    <div className="stats-grid">
      <div className="stat-card">
        <div className="stat-top">Primary language</div>
        <div className="stat-number" style={{ fontSize: 20 }}>
          {codebase.language || "Not specified"}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-top">GitHub stars</div>
        <div className="stat-number">
          {Number(codebase.stars || 0).toLocaleString()}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-top">Files listed</div>
        <div className="stat-number">{codebase.files?.length || 0}</div>
      </div>
    </div>

    <div className="search-panel">
      <h2>README preview</h2>
      <div className="readme-content">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {codebase.readme || "This repository has no readable README."}
        </ReactMarkdown>
      </div>
    </div>

    <div className="search-panel">
      <h2>Repository file tree</h2>
      {codebase.files?.length ? (
        <div className="guide-checklist">
          {codebase.files.map((file) => (
            <div key={file}>
              <span>↳</span>
              <div>
                <code>{file}</code>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p>No files were returned.</p>
      )}
      {codebase.truncated && (
        <p className="notice">
          GitHub truncated the repository tree. Only the returned files are shown.
        </p>
      )}
    </div>
  </section>
)}

            </section>
          )}
          <footer className="footer"><span>RepoCompass</span><span>Built to make open source more approachable.</span></footer>
        </div>
      </main>
      <ContributionPlanDialog issue={selectedPlan} onClose={() => setSelectedPlan(null)} />
    </div>
  );
}

function isErrorNotice(message) {
  return /^(Could not|Enter |Select |Describe )/.test(message);
}

function ResultSection({ notice, results, type }) {
  return (
    <section className="results-section">
      <div className="results-heading">
        <div><h2>Explore results</h2><p>
  {type === "issue"
    ? `${results.length} issues returned by the API`
    : `${results.length} projects returned by the API`}
</p></div>
      <span className="demo-badge">
        LIVE API
      </span>
      </div>
      {notice && <div className={`notice ${isErrorNotice(notice) ? "error" : ""}`} role={isErrorNotice(notice) ? "alert" : "status"}>{notice}</div>}
      {results.length === 0 ? (
        <div className="empty-state">No results were returned. Try changing your search preferences.</div>
      ) : (
        <div className="results-list">
          {results.map((item, index) => (
            <article className="result-card" key={item.title || item.name}>
              <div className="result-number">0{index + 1}</div>
              <div className="result-body">
              <div className="result-repo">{item.repo || item.name}</div>
                <h3>{item.title || item.name}</h3>
                <p>{item.description}</p>
                <div className="result-tags">
                  <span>{item.language}</span>
                  {item.label && <span className="label-tag">{item.label}</span>}
                  {item.stars && <span>★ {item.stars}</span>}
                </div>
              </div>
              <a className="result-open" href={item.url} target="_blank" rel="noreferrer" aria-label="Open GitHub">↗</a>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

export default App;
