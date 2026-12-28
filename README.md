# TaskFlow — Task management workspace

## Live demos

- [Railway](https://taskflow-production-719efe36.up.railway.app) — latest independent build succeeded.
- [Render](https://madhu-taskflow-v2.onrender.com) — configured independent service; check build status before use.


Independent original responsive HTML/CSS/JavaScript interface with Kanban board, list view, search, priority filters, due dates, drag-and-drop, CSV export and browser sample mode.

## Stack
Python FastAPI · SQLite

Design reference: Linear issue management patterns. No proprietary code copied.

## Run locally
```sh
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8080
```
Open http://localhost:8080; API docs /docs. Server operations require TASK_API_KEY configured privately and X-Access-Token on requests. Set TASK_DB to a durable volume path for persistence. Use fictional data only; no multi-user accounts or production access controls.

## Deployment
Dockerfile at repo root; /health check. See VALIDATION.md.
