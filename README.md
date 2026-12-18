# EDMO 360 Campaign Planner

Campaign planner for **Connected University**, a fictional institution. A marketing user turns an event brief into channel recommendations, editable drafts, and a simulated launch. An admissions advisor can sign in but cannot use the planner.

Estimated registrations are planning math (`floor(budget / cost per registration)`). They are not guaranteed registrations, admissions, or career outcomes. Launch does not call Meta, LinkedIn, Google, or an email provider.

## Features

1. **Event brief.** Event type, program, title, date, time, audience, registration goal, and paid budget. Required fields, dates, and non-negative numbers are validated. The brief is stored before recommendations exist.
2. **Recommendations.** Four to six channels chosen from Meta, LinkedIn, Google Search, Retargeting, Organic, and Email. Each card shows the audience, the reason, an editable budget, the cost-per-registration assumption, and estimated registrations. Users can select or deselect options. Selected paid budgets cannot exceed the brief’s paid budget. The screen shows paid spend, owned-channel budgets, and estimated registrations against the goal.
3. **Drafts.** After the plan is approved, the app creates ad copy for every selected channel, one landing page, and one registration form. Each asset can be previewed, edited, saved, regenerated, and approved. Regeneration uses the next template variation.
4. **Checks.** The API rejects approval when a Google headline exceeds 30 characters, a Google description exceeds 90 characters, copy promises guaranteed admission or career outcomes, or the registration form has no explicit email-consent field.
5. **Launch.** A confirmation step runs only when every asset is approved. The campaign status becomes Launched and the result page lists what went live.
6. **Roles and audit.** Marketing users have the full workflow. Admissions advisors are blocked in the interface and receive HTTP 403 from planner APIs. Approvals, edits (including regeneration), and launches are stored with user, timestamp, campaign, and action details.

The app works offline with the template generator. No paid API is required.

## Tech stack

| Layer | Choices |
| --- | --- |
| Frontend | React 18, Vite, JavaScript, Tailwind CSS, React Router, Axios, Lucide React |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy |
| Local database | SQLite file `backend/edmo.db` |
| Production database | PostgreSQL via `DATABASE_URL` (psycopg) |
| Tests | Pytest and FastAPI `TestClient` |

## Project structure

```text
edmo-360-campaign-planner/
  frontend/                React app
    src/pages/             Login, dashboard, brief, plan, drafts, editor, review, launch, results, audit
    src/components/        Layout, previews, shared controls
    vercel.json            SPA fallback
    .env.example
  backend/
    app/main.py            App factory, CORS, health
    app/models.py          Users, campaigns, recommendations, assets, audit logs
    app/routers/           Auth, campaigns, assets, audit
    app/services/          Recommendations, validation, workflow, audit
    app/services/generation/
      base.py              TextGenerator interface
      template.py          Offline generator
      llm.py               Optional OpenAI-compatible provider
      factory.py           Selects an implementation
    tests/                 Isolated SQLite tests
    requirements.txt
    Procfile
    runtime.txt
    .env.example
  render.yaml
  README.md
  .gitignore
  .env.example
```

## Architecture

```mermaid
flowchart LR
  subgraph browser [Browser]
    UI[React planner]
  end
  subgraph api [FastAPI]
    Auth[JWT and role checks]
    Flow[Brief, plan, drafts, launch]
    Rules[Validation gates]
    Gen[TextGenerator]
    Templates[Template generator]
    LLM[Optional LLM provider]
  end
  DB[(SQLite or PostgreSQL)]
  UI -->|Bearer token| Auth
  Auth --> Flow
  Flow --> Rules
  Flow --> Gen
  Gen --> Templates
  Gen --> LLM
  Flow --> DB
  Rules --> DB
```

The browser never decides whether an approval or launch is allowed. Those checks run in `app/services/validation.py` and `app/services/workflow.py`.

## Database schema

```mermaid
erDiagram
  users ||--o{ campaigns : owns
  users ||--o{ audit_logs : writes
  campaigns ||--o{ recommendations : has
  campaigns ||--o{ assets : has
  campaigns ||--o{ audit_logs : records
  recommendations ||--o| assets : "optional ad source"

  users {
    int id
    string email
    string role
    string password_hash
  }
  campaigns {
    int id
    string status
    string event_date
    int registration_goal
    float paid_budget
    string launch_summary
  }
  recommendations {
    int id
    string channel
    float budget
    float cost_per_registration
    int estimated_registrations
    bool selected
    bool is_paid
  }
  assets {
    int id
    string kind
    string channel
    text content
    string status
    int variation
  }
  audit_logs {
    int id
    string action
    text details
    datetime created_at
  }
```

Campaign status moves from `draft` to `recommended`, `plan_approved`, `drafts_ready`, and `launched`. Asset status is `draft` or `approved`. Editing or regenerating an approved asset returns it to `draft`.

SQLite is created on startup and kept as a file, so local data survives a page reload and a backend restart. Tests use a separate in-memory or temporary database.

## Main API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/auth/login` | Email and password, returns a JWT |
| GET | `/api/auth/me` | Current user |
| POST | `/api/campaigns` | Save an event brief |
| GET | `/api/campaigns` | List campaigns |
| GET | `/api/campaigns/{id}` | Brief, recommendations, assets, totals |
| POST | `/api/campaigns/{id}/recommendations` | Generate 4–6 recommendations |
| PUT | `/api/campaigns/{id}/recommendations` | Update budgets and selection |
| POST | `/api/campaigns/{id}/approve-plan` | Approve the selected plan |
| GET | `/api/campaigns/{id}/assets` | List assets |
| POST | `/api/campaigns/{id}/assets/generate` | Create drafts |
| PUT | `/api/assets/{id}` | Save edits |
| POST | `/api/assets/{id}/regenerate` | Next template variation |
| POST | `/api/assets/{id}/validate` | Run checks without approving |
| POST | `/api/assets/{id}/approve` | Approve one asset |
| POST | `/api/campaigns/{id}/launch` | Simulated launch (`confirmed: true`) |
| GET | `/api/audit-logs` | Audit history |
| GET | `/api/health` | Process health and active generator name |

Planner routes require a marketing user. Missing or invalid tokens return 401. An advisor token returns 403.

## Authentication and roles

Passwords are hashed with PBKDF2-HMAC-SHA256 (260,000 iterations) and a random salt. The API issues an HS256 JWT from `SECRET_KEY`. The React app stores the token in `localStorage` and sends `Authorization: Bearer`.

| Role | Email | Password | Access |
| --- | --- | --- | --- |
| Marketing | `marketing@example.edu` | `Marketing123!` | Full planner and audit history |
| Admissions advisor | `advisor@example.edu` | `Advisor123!` | Sign-in only. UI shows a blocked page. APIs return 403 |

These are fictional demo accounts. Change `SECRET_KEY` before any shared deployment. The frontend bundle does not contain the JWT secret or an LLM key.

## Campaign recommendation logic

Channel assumptions live in `backend/app/constants.py`.

| Channel | Paid? | Cost per registration | Default treatment |
| --- | --- | --- | --- |
| Meta | Yes | $28 | Share of the paid budget |
| LinkedIn | Yes | $55 | Added for professional or graduate audiences, or paid budgets of $3,000+ |
| Google Search | Yes | $40 | Always included |
| Retargeting | Yes | $18 | Added when the paid budget is at least $1,000 |
| Organic | No | $6 | Planning budget $180, not part of the paid cap |
| Email | No | $4 | Planning budget $120, not part of the paid cap |

The base set is Meta, Google Search, Organic, and Email, so there are always at least four options. LinkedIn and Retargeting raise the count to five or six.

Paid dollars are split by channel weight and rounded in cents so the selected default paid total matches the brief. Estimated registrations use:

```text
floor(budget / cost_per_registration)
```

Owned-channel budgets are editable and visible, and they do not count toward the paid cap. A negative budget is rejected. If the selected paid total is above the brief, both the screen and `PUT /api/campaigns/{id}/recommendations` refuse the save.

## Text generation

`TextGenerator` defines three operations: ad copy, landing page, and registration form.

- **Template generator** is the default. It is deterministic, offline, and keeps Google strings inside the character limits. It always includes an `email_consent` checkbox. Variation `0`, `1`, `2`, and `3` are different templates. Further regenerations cycle those templates with a new variation number.
- **LLM provider** (`app/services/generation/llm.py`) calls an OpenAI-compatible chat completions endpoint. The key is read from `LLM_API_KEY`. It is not hardcoded. If the key is missing, or a call fails, the factory uses the template generator so the assignment still runs.

Set `TEXT_PROVIDER` to `auto` (default), `template`, or `llm`.

## Validation rules

Checked on the server when an asset is approved:

- Google Search headline: required, maximum 30 characters.
- Google Search description: required, maximum 90 characters.
- Misleading promises: phrases such as guaranteed admission, guaranteed outcomes, guaranteed employment, guaranteed career results, and close regex variants.
- Registration form: an explicit email-consent checkbox (`email_consent`, or a consent checkbox whose label is clearly about email).

Invalid assets can be saved as drafts. They cannot be approved. Launch checks that every asset status is `approved` and that the client sent `confirmed: true`.

## Approval workflow

1. Save the brief.
2. Generate recommendations and edit selection or budgets.
3. Approve the plan. This writes an audit entry.
4. Generate drafts.
5. Edit or regenerate individual assets. Each save or regeneration writes an audit entry and clears approval.
6. Approve each asset. The API runs validation again.
7. Open launch, check the confirmation box, and launch. The API records the launch and stores the list of assets that went live.

## Local installation

Use two terminals from the project root. Python 3.12 and Node.js 20+ are expected.

Windows PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
backend\.venv\Scripts\uvicorn app.main:app --reload --app-dir backend
npm install --prefix frontend
npm run dev --prefix frontend
```

Run the `uvicorn` command and `npm run dev` in separate terminals. That is five commands.

macOS or Linux:

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
backend/.venv/bin/uvicorn app.main:app --reload --app-dir backend
npm install --prefix frontend
npm run dev --prefix frontend
```

Open [http://localhost:5173](http://localhost:5173). The API is [http://127.0.0.1:8000](http://127.0.0.1:8000) and interactive docs are at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

The Vite dev server proxies `/api` to port 8000 when `VITE_API_URL` is empty. Copy `frontend/.env.example` to `frontend/.env.local` if you want the browser to call `http://localhost:8000` directly. Copy `backend/.env.example` to `backend/.env` when you want to override secrets or the database URL, and start uvicorn from `backend/` so that file is picked up. The default SQLite path is always resolved inside `backend/`.

## Demo credentials

- Marketing: `marketing@example.edu` / `Marketing123!`
- Admissions advisor: `advisor@example.edu` / `Advisor123!`

The sign-in page can fill either account. You still submit the form yourself.

## Environment variables

Backend:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | JWT signing secret. Required in production. |
| `DATABASE_URL` | Default `sqlite:///./edmo.db`. Use a PostgreSQL URL on Render. `postgres://` is rewritten to `postgresql+psycopg://`. |
| `CORS_ORIGINS` | Comma-separated browser origins. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Default 720. |
| `TEXT_PROVIDER` | `auto`, `template`, or `llm`. |
| `LLM_API_KEY` | Optional. Empty means templates. |
| `LLM_MODEL` | Default `gpt-4o-mini`. |
| `LLM_BASE_URL` | Default `https://api.openai.com/v1`. |

Frontend:

| Variable | Purpose |
| --- | --- |
| `VITE_API_URL` | API origin with no trailing slash. Empty in local dev uses the Vite proxy. Set on Vercel at build time. |

Do not commit `.env` files or real keys.

## Running tests

From `backend/` with the virtual environment active:

```powershell
.\.venv\Scripts\python -m pytest
```

```bash
.venv/bin/python -m pytest
```

Tests cover marketing login, invalid login, advisor 403s, negative budgets and goals, recommendation math and the paid cap, Google headline and description limits, guaranteed-admission language, missing email consent, blocked launch, successful simulated launch, audit entries for edit, approval, and launch, template regeneration, generator selection, and SQLite data surviving a new app process. Each test uses its own database, not `edmo.db`.

## Deployment

This repository is prepared for deployment. It has not been deployed from this workspace.

### Backend on Render

1. Push the project to a Git host Render can read.
2. Create a **PostgreSQL** database in the Render dashboard. SQLite on Render’s ephemeral disk is wiped on restart, so do not use the local SQLite file in production.
3. Create a **Web Service**. Set the root directory to `backend` if the service is not using `render.yaml`.
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Environment variables:
   - `SECRET_KEY`: a long random string
   - `DATABASE_URL`: the Internal Database URL from the Postgres instance. The app accepts `postgres://` and `postgresql://`.
   - `CORS_ORIGINS`: the Vercel origin, for example `https://your-app.vercel.app`
   - `TEXT_PROVIDER`: `template` unless you intentionally set `LLM_API_KEY`
   - `LLM_API_KEY`: leave unset for the offline generator
7. Deploy and open `https://<service>.onrender.com/api/health`. You should see `"status": "ok"` and `"text_generator": "template"`.
8. `render.yaml` at the repository root describes the same web service. Create the Postgres instance yourself and paste its URL into `DATABASE_URL` so a blueprint does not choose a database plan for you.

Demo users are created on startup if those emails are missing.

### Frontend on Vercel

1. Import the repository. Set the project **Root Directory** to `frontend`.
2. Framework preset: Vite. Build command: `npm run build`. Output directory: `dist`.
3. Add `VITE_API_URL` with the Render origin and no trailing slash, for example `https://edmo-360-api.onrender.com`.
4. `frontend/vercel.json` rewrites unknown paths to `index.html` so React Router refreshes work.
5. Redeploy the frontend after the API URL is set. Vite reads `VITE_API_URL` at build time.
6. Confirm the Render `CORS_ORIGINS` value exactly matches the Vercel URL, including `https`.

### Check that the two sides talk

1. Open the Vercel site and sign in as `marketing@example.edu`.
2. Create a brief. If the network tab shows the Render host and a 201, the API URL is correct.
3. If the browser reports a CORS error, compare `CORS_ORIGINS` with the Vercel origin and redeploy the API.
4. If requests go to the Vercel domain instead of Render, `VITE_API_URL` was empty at build time. Set it and redeploy.
5. Sign in as the advisor and confirm the blocked page. A direct `POST /api/campaigns` with that token should return 403.

## Key technical decisions

- One `TextGenerator` interface so templates and an optional LLM are interchangeable. The product path does not depend on a model being available.
- Server-side role checks, budget caps, character limits, promise checks, consent checks, and launch gates. The UI mirrors them so errors are understandable, and direct API calls hit the same rules.
- JSON text columns for asset content so SQLite and PostgreSQL stay on the same models.
- Paid and owned budgets are separate. The formula in the assignment still applies to every channel, without pretending organic email has a zero result or spending the paid budget twice.
- Editing an approved asset clears approval so launch cannot ship copy that was changed after review.
- PBKDF2 from the Python standard library avoids a platform-specific password package while still salting and stretching passwords.

## Limitations

- Launch is simulated. There is no live ad account, pixel, or inbox.
- Copy is template-based unless you configure an LLM. Templates are specific to the brief, not a brand studio.
- Registration estimates are assumptions from the costs above.
- The demo institution is single-tenant. Any marketing user can see campaigns created in that database.
- Advisor access is a hard block, not a read-only admissions view.
- The optional chat planner from the assignment stretch goal is not included.

## What I would build next

- The stretch chat panel, with the same APIs and an explicit confirm step before approve or launch.
- Channel-specific limits beyond Google, plus a diff when an asset is regenerated.
- Comments on an asset before approval.
- A real launch adapter behind the same confirmation endpoint, still off by default.
- Organization membership so marketing users only see their own school.

## AI tools used during development

AI assisted development was used in this project, primarily through Cursor (Grok 4.7), to accelerate implementation and problem-solving.

The coding agent assisted with project scaffolding, frontend and backend implementation, API integration, validation logic, test cases, debugging, and documentation, based on the requirements in the EDMO 360 assignment.

I reviewed and tested the generated implementation, made adjustments where needed, and used the project to understand the application architecture, API flow, database interactions, role-based access, and approval workflow.

The application uses an offline template-based generator by default. An optional LLM integration can be enabled through environment configuration.

No API keys or other secrets are committed to the repository. Deployment and environment configuration are handled separately.