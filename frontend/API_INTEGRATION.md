# Frontend API integration notes

The frontend reads its base URL from `VITE_API_BASE_URL`; it defaults to `http://127.0.0.1:8000` for local development. No API keys are stored in the browser.

## Existing requests kept by the UI

These routes and parameters were already used by the frontend and remain unchanged. The backend route files and backend README available in this checkout are empty, so the request and response contracts still need confirmation from the backend owner.

| Request | Query parameters | Response fields currently consumed by the UI |
| --- | --- | --- |
| `GET /api/issues` | `languages`, `interest`, `limit=10` | `count`; `issues` array. Each item is displayed using `title`, `repo`, `description`, `language`, `labels` (first entry), `stars`, and `url`. |
| `GET /api/projects` | `idea`, `limit=10` | `count`; `projects` array. Items are displayed using `name`, `description`, `language`, `stars`, and `url`. |
| `GET /api/codebase` | `url` | Object displayed using `name`, `description`, `url`, `language`, `stars`, `readme`, `files` (array of paths), and optional `truncated`. |

The client checks for the list fields required by the existing issue and project result views and shows request errors in the UI. Please confirm the fields, nullable values, and error response body with the backend teammate before treating these shapes as a shared API specification.

## Information needed for personalization and coaching

The username is currently a local preference label only. No GitHub profile lookup is made. Language and skill selections are also local UI preferences; the existing issues request sends selected languages and interest only.

To replace the explicitly labeled preview recommendations and coaching examples, please provide:

1. Whether recommendations use an existing route or a new one, its method and parameters, and how goal, languages, skills, and username should be passed.
2. The response shape for recommended repositories and issues, including stable IDs, title, repository, issue URL, description, difficulty enum, effort estimate, language, and required skills.
3. Whether the issue coach uses an existing route or a new one, its method and parameters, and the response shape for problem explanation, implementation approach, files to inspect, suggested tests, and ordered contribution steps.
4. Error and empty-result response conventions, plus whether the service provides loading/status metadata or a generated-content indicator.

Until those details are confirmed, `src/data/previewRecommendations.js` is frontend-only mock content and is not presented as live or AI-generated output.
