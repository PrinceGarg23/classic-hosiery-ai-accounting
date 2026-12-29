# Deployment Guide

Deployment configuration is included in the repository. No production
deployment is performed automatically; follow the steps below to publish.

## Architecture

- **Backend API** — Render (Docker, `render.yaml` blueprint, health check `/health`)
- **Database** — Render PostgreSQL (included in the blueprint)
- **Frontend** — Vercel (`frontend/vercel.json`, Vite build)

## Backend (Render)

1. In the Render dashboard, select **New → Blueprint** and connect this repository.
2. The blueprint provisions the API service and PostgreSQL database.
3. Set the environment variables from the checklist below.
4. Run migrations once from the Render shell: `cd backend && alembic upgrade head`.
5. Verify health: `GET https://<api>.onrender.com/health` returns `{"status":"ok"}`.

## Frontend (Vercel)

1. In Vercel, select **New Project**, import this repository, and set
   **Root Directory** to `frontend`.
2. Set `VITE_API_BASE_URL=https://<api>.onrender.com`
   (see `frontend/.env.example`; leave unset locally so the Vite proxy is used).
3. After deployment, add the Vercel URL to the backend `CORS_ORIGINS`.

## Environment Variable Checklist

| Variable | Service | Required | Notes |
|---|---|---|---|
| `DATABASE_URL` | Render (automatic) | Yes | Provided by the blueprint database |
| `JWT_SECRET` | Render (auto-generated) | Yes | Never commit to the repository |
| `APP_ENV=production` | Render | Yes | |
| `DEBUG=false` | Render | Yes | |
| `CORS_ORIGINS` | Render | Yes | Exact frontend origin |
| `BUSINESS_STATE_CODE` | Render | Yes | `07` = Delhi |
| `BUSINESS_NAME/GSTIN/ADDRESS` | Render | For production | Invoice header; demo defaults otherwise |
| `LLM_PROVIDER` | Render | Optional | Defaults to `rule_based` |
| `LLM_API_KEY` | Render | Optional | Only when enabling an LLM provider |
| `VITE_API_BASE_URL` | Vercel | Yes | Backend URL |

## Security Notes

- Real business data, GSTINs, and secrets must never be committed; keep them
  in hosting environment variables only.
- Remove demo users (`*@demo.example.com`) or change their passwords before
  production use.
- Free tiers may cold-start; use a paid plan for daily business operations.
