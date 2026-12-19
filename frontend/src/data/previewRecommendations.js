// These examples are UI preview content only. They are not returned by an API.
export const previewRecommendations = [
  {
    id: "docs-onboarding",
    repo: "freeCodeCamp/freeCodeCamp",
    title: "Improve beginner learning resources",
    level: "Beginner",
    effort: "Short",
    time: "2–3 hours",
    language: "JavaScript",
    skills: ["JavaScript", "Technical writing"],
    description: "Make a getting-started resource clearer for new contributors.",
    url: "https://github.com/freeCodeCamp/freeCodeCamp/issues",
    problem: "New contributors can struggle to find a clear first path through a large learning project. This sample issue focuses on making one beginner resource easier to follow.",
    approach: ["Choose one onboarding page and identify unclear steps.", "Check related documentation for the project's preferred terminology.", "Propose a small edit and ask a maintainer to confirm the intended scope."],
    files: ["CONTRIBUTING.md", "docs/", "README.md"],
    tests: ["Run the documentation link checker, if available.", "Preview the page and verify links and formatting."],
    plan: ["Read the contribution guide and issue discussion.", "Reproduce the confusing step as a first-time contributor.", "Make a focused documentation change.", "Check links, formatting, and spelling.", "Open a pull request describing the user impact."],
  },
  {
    id: "fastapi-errors",
    repo: "fastapi/fastapi",
    title: "Add examples for API error handling",
    level: "Intermediate",
    effort: "Medium",
    time: "4–6 hours",
    language: "Python",
    skills: ["Python", "APIs", "Testing"],
    description: "Add a practical example that shows how an API can return useful errors.",
    url: "https://github.com/fastapi/fastapi/issues",
    problem: "Developers benefit from examples that show how expected errors are represented and tested in an API application.",
    approach: ["Find the closest existing tutorial example.", "Match its structure and style before adding new concepts.", "Keep the example small and demonstrate one error path."],
    files: ["docs_src/", "docs/en/docs/", "tests/"],
    tests: ["Run the documentation example tests.", "Run the relevant API test module."],
    plan: ["Read the issue and contribution guide.", "Locate similar examples and their tests.", "Draft the example using established project conventions.", "Add or update tests for the example.", "Run the relevant checks and open a pull request."],
  },
  {
    id: "react-a11y",
    repo: "facebook/react",
    title: "Improve accessibility guidance in component docs",
    level: "Advanced",
    effort: "Long",
    time: "1–2 days",
    language: "JavaScript",
    skills: ["JavaScript", "Accessibility", "React"],
    description: "Review a documentation area and clarify guidance for accessible component behavior.",
    url: "https://github.com/facebook/react/issues",
    problem: "Accessibility details can be easy to miss when guidance is spread across multiple sections. This sample task asks for a consistent explanation and references.",
    approach: ["Map the relevant docs and identify duplicated guidance.", "Confirm recommendations against platform accessibility behavior.", "Propose a scoped doc update for maintainer feedback."],
    files: ["www/", "fixtures/", "packages/react-dom/"],
    tests: ["Run documentation checks.", "Run relevant rendering and accessibility tests where available."],
    plan: ["Review the issue and linked discussions.", "Trace related documentation and implementation references.", "Draft a consistent, scoped proposal.", "Validate examples and references.", "Request review from maintainers before expanding the scope."],
  },
];

export const difficultySteps = [
  { level: "Beginner", detail: "Start with docs, small fixes, and clearly scoped tasks." },
  { level: "Intermediate", detail: "Build confidence with tests, examples, and focused features." },
  { level: "Advanced", detail: "Take on broader changes that need deeper project context." },
];

export const goalOptions = [
  "Make my first contribution",
  "Contribute regularly",
  "Build a specific skill",
  "Explore a new project",
];

export const languageOptions = ["JavaScript", "Python", "TypeScript", "Java", "Go", "Rust"];
export const skillOptions = ["Frontend", "Backend", "Testing", "Documentation", "Accessibility", "AI / ML"];
