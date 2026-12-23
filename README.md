# LLM Llamas

We're building a dashboard for monitoring AI agents as they work together. This is our Husky Coding Project.

The backend turns sample messages into a graph with NetworkX. The dashboard fetches it from `/demo/graph` and draws it with React Flow. Two messages from Planner to Researcher show up as one arrow labeled **2 interactions**. Select **Run sample trace** to highlight the flagged interaction and see which later interaction could have exposed Reviewer.

## Run it locally

Open two terminals at the repo root. The same commands work in Windows PowerShell and on macOS.

**Backend.** Install [uv](https://docs.astral.sh/uv/getting-started/installation/). It can download Python 3.11 and sets up the environment from the lockfile.

```sh
cd backend
uv sync --locked --python 3.11
uv run --locked uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Visit <http://127.0.0.1:8000/health> and look for `{"status":"ok"}`.

**Dashboard.** Install [Node.js](https://nodejs.org/) 22.13 or later in the 22.x series, or use Node.js 24 or later.

```sh
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173>. Keep the backend running so the dashboard can load the graph. If PowerShell blocks `npm`, use `npm.cmd`.

If you move the API to a different address, set `VITE_API_URL` in `frontend/.env.local` and restart Vite. If you move the dashboard to port 5174, set `FRONTEND_ORIGIN` before starting the backend. In PowerShell, use `$env:FRONTEND_ORIGIN = "http://localhost:5174"`. On macOS, use `export FRONTEND_ORIGIN=http://localhost:5174`. See [.env.example](.env.example) for the settings.

## Before opening a PR

- From `backend/`, run `uv run --locked pytest` and `uv run --locked ruff check .`.
- From `frontend/`, run `npm run lint`, `npm run typecheck`, and `npm run build`.

GitHub Actions runs the backend and frontend checks on Windows and macOS. See [CONTRIBUTING.md](CONTRIBUTING.md) for how we handle branches and reviews.

## Where to work

- `backend/` has the FastAPI routes, Pydantic event models, NetworkX graph builder, and tests.
- `frontend/` has the Vite, React, and TypeScript app, including the graph and API client.
- `experiments/orbit/` has the [optional ORBIT and Inspect AI setup](experiments/orbit/README.md).
- `docs/` has the [integration plan](docs/integrations.md).

Next, we want to turn ORBIT and Inspect AI logs into the same kind of events the demo uses. The plan is to use graph analysis, custom rules, and Prompt Guard 2 to flag suspicious activity, store sessions and findings in Supabase PostgreSQL, and send live updates to the dashboard with Supabase Realtime.
