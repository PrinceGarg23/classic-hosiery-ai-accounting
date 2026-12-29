# Deployment guide (config ready, deploy Prince ke haan par)

Phase 3 me sirf config taiyaar hai — koi account signup ya actual deploy
nahi kiya gaya. Jab Prince bole, neeche wale steps se live hoga.

## Architecture

- **Backend API** → Render (Docker, `render.yaml` blueprint, health check `/health`)
- **Database** → Render PostgreSQL (blueprint me included)
- **Frontend** → Vercel (`frontend/vercel.json`, Vite build)

## Backend (Render)

1. Render dashboard → New → Blueprint → ye GitHub repo connect karo.
2. `render.yaml` se API + database ban jayenge.
3. Environment variables set karo (checklist neeche).
4. Pehli baar migrations chalao: Render shell me `cd backend && alembic upgrade head`
   (Docker image me `app/` hai; migrations ke liye repo se chalana hoga —
   ya pehle deploy par `init_db` tables bana dega, phir Alembic baseline lo).
5. Health check: `GET https://<api>.onrender.com/health` → `{"status":"ok"}`.

## Frontend (Vercel)

1. Vercel → New Project → repo import karo, **Root Directory = `frontend`**.
2. Environment variable: `VITE_API_BASE_URL=https://<api>.onrender.com`
   (note: abhi frontend relative `/api/v1` paths use karta hai; deploy se
   pehle `frontend/src/constants/index.ts` me `API_BASE` ko is env var se
   jodna hoga — ye chhota change deploy wale din karenge).
3. Deploy ke baad Vercel URL ko backend ke `CORS_ORIGINS` me daalo.

## Environment variable checklist

| Variable | Kahan | Zaroori? | Note |
|---|---|---|---|
| `DATABASE_URL` | Render (auto) | Haan | Blueprint database se aata hai |
| `JWT_SECRET` | Render (auto-generate) | Haan | Kabhi repo/chat me nahi |
| `APP_ENV=production` | Render | Haan | |
| `DEBUG=false` | Render | Haan | |
| `CORS_ORIGINS` | Render | Haan | Frontend ka exact origin |
| `BUSINESS_STATE_CODE` | Render | Haan | `07` = Delhi |
| `BUSINESS_NAME/GSTIN/ADDRESS` | Render | Real use par | Invoice header; abhi dummy defaults |
| `LLM_PROVIDER` | Render | Optional | `rule_based` default |
| `LLM_API_KEY` | Render | Optional | Sirf LLM on karne par |
| `VITE_API_BASE_URL` | Vercel | Haan | Backend URL |

## Safety rules

- Real dukaan ka data, GSTIN, ya secrets kabhi repo me nahi — sirf hosting
  env vars me.
- Demo users (`*@demo.example.com`) real deployment se pehle hatao / password badlo.
- Free tiers so jate hain (cold start) — demo ke liye theek, dukaan ke roz
  ke use ke liye paid plan sochna hoga.
