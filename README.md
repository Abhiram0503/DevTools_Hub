# DevTools Full-Stack App

React + Vite + FastAPI + PostgreSQL + Docker Compose.

## Run

Install Docker Desktop, then from this folder run:

```bash
docker compose up --build
```

Open http://localhost:3000

API docs: http://localhost:8000/docs

Stop:

```bash
docker compose down
```

The PostgreSQL Docker volume persists between normal `down` and `up`.

## GitHub

```bash
git init
git add .
git commit -m "Initial full stack app"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
