# FounderDueDiligence AI

FastAPI backend + React frontend for a hackathon MVP that ingests startup diligence inputs, runs first-pass AI diligence, and returns structured scores plus an investment memo.

## Backend Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=your_key_here # optional; fallback demo analysis works without it
uvicorn app.main:app --port 8000
```

Open API docs at:

```text
http://127.0.0.1:8000/docs
```

## Frontend Quickstart

In a second terminal:

```bash
npm install
cp .env.example .env
npm run dev
```

Frontend runs on Vite and expects backend URL from `.env`:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Backend Endpoints

- `POST /upload-deck` uploads a pitch deck PDF and stores extracted text sections.
- `POST /analyze-startup` analyzes founder bio, website text, market notes, and optionally a stored deck.
- `GET /memo/{id}` retrieves a previously generated memo.
- `GET /health` returns basic process health.
- `GET /ready` checks database readiness and runtime mode.

## Frontend Features

- Upload page with startup name, pitch deck PDF, founder bio, product text, market notes, and traction notes
- Optional frontend API key header support via `VITE_APP_API_KEY`
- AI analysis trigger with polished loading and error states
- Results dashboard with:
	- startup name
	- overall score
	- founder/market/product/traction score cards
	- red flags and strengths
	- diligence questions
	- full investment memo
	- memo download button

## Demo Flow

1. Upload a PDF deck with `POST /upload-deck`.
2. Copy the returned `deck_id`.
3. Call `POST /analyze-startup` with the `deck_id` and text inputs.
4. Fetch the memo later using `GET /memo/{memo_id}`.

## Real Startup Mode

For real diligence, create a local `.env` file and require OpenAI analysis:

```bash
VITE_API_BASE_URL=http://localhost:8000
APP_ENV=production
APP_API_KEY=replace_with_a_long_random_server_key
VITE_APP_API_KEY=replace_with_the_same_key_for_private_demo_deployments
ALLOWED_ORIGINS=https://your-frontend-domain.com
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
REQUIRE_OPENAI=true
VITE_REQUIRE_OPENAI=true
```

When `REQUIRE_OPENAI=true`, the backend refuses to use fallback analysis. This prevents demo-quality output from being mistaken for real diligence.

For better accuracy, provide actual website/product text, traction notes, founder background, market notes, and a text-readable PDF deck. A URL alone is not enough because the MVP does not crawl websites.

## Business Readiness Notes

This codebase now has the minimum guardrails for a private beta:

- Environment-based config in `.env`
- Optional API-key protection with `APP_API_KEY`
- CORS restrictions with `ALLOWED_ORIGINS`
- Upload size control with `MAX_UPLOAD_MB`
- Request IDs and backend request logging
- SQLite readiness checks and WAL mode
- Explicit investment disclaimer in memo output

Before selling this as a real product, add user accounts, organization-level access control, encrypted file storage, deletion/export workflows, billing, monitoring, evals against known diligence cases, and legal review of all investment-adjacent language.
