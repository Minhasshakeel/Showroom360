# Showroom360

Multi-showroom car dealership ERP/CRM built with React, Flask and PostgreSQL.

## Architecture
- `frontend/`: React + Vite UI
- `api/`: Flask API entrypoint for Vercel
- `backend/`: Flask application, SQLAlchemy models and API routes
- PostgreSQL via `DATABASE_URL`; SQLite is supported for local development only.

## Local setup
1. Python 3.11+ and Node.js 20+ required.
2. Copy `.env.example` to `.env` and set a strong `JWT_SECRET_KEY` and `DATABASE_URL`.
3. Backend: `pip install -r requirements.txt` then `flask --app api.index run --debug`.
4. Frontend: `cd frontend && npm install && npm run dev`.

## Vercel
Import this repository into Vercel. Set `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, and `FLASK_ENV=production`. The root `vercel.json` routes `/api/*` to Flask and the remaining paths to the Vite build.

Do not commit secrets or production database credentials.