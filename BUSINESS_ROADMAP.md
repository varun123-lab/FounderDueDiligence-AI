# FounderDueDiligence AI Business Roadmap

This app is now suitable for private beta demos, but it is not yet a full commercial diligence platform.

## Current Readiness

- FastAPI backend with modular analysis pipeline
- React frontend connected to backend
- OpenAI-required mode for real analysis
- Optional API key protection
- CORS controls
- Upload limits
- Request IDs and server logging
- SQLite persistence for local/private beta usage
- Memo disclaimer and evidence-quality warnings

## Before Charging Customers

1. Add accounts and organizations
   - User signup/login
   - Team workspaces
   - Role-based access for analysts, partners, and admins

2. Upgrade storage
   - PostgreSQL for structured data
   - Encrypted object storage for uploaded decks
   - Deletion and export workflows

3. Add security and compliance foundations
   - Audit logs
   - Data retention settings
   - Terms, privacy policy, and legal review
   - Clear positioning as diligence support, not investment advice

4. Improve analysis accuracy
   - Web extraction for startup URLs
   - Evidence citations tied to deck pages or source text
   - Market/competitor research integrations
   - Customer-reference and traction verification workflows
   - Evaluation set with known startup cases and expected outputs

5. Build investor workflow
   - Deal pipeline dashboard
   - Saved companies
   - Compare startups
   - Partner-ready memo export
   - Collaboration and comments

6. Monetization
   - Stripe billing
   - Free trial limits
   - Usage metering by memo, seat, or fund
   - Admin dashboard for customer support

## Production Architecture Target

- Frontend: React/Vite deployed to Vercel or Netlify
- API: FastAPI deployed to Render, Fly.io, Railway, or AWS
- Database: Postgres
- File storage: S3-compatible encrypted bucket
- Background jobs: Celery/RQ/Arq for PDF parsing and analysis
- Observability: Sentry plus structured logs
- Auth: Clerk, Auth0, Supabase Auth, or custom OAuth
