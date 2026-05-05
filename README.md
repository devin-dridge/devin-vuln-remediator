# Devin Vulnerability Remediator

A minimal event-driven automation that turns a GitHub issue labeled `devin-remediate` into a Devin remediation session.

This project is the orchestration layer only. Devin runs remotely on Cognition infrastructure. The Docker container receives events, calls the Devin API, records task state, and optionally comments back on GitHub.

## Architecture

```text
GitHub issue labeled devin-remediate
        ↓
GitHub Action / webhook
        ↓
FastAPI orchestrator in Docker
        ↓
Devin API session
        ↓
Devin remediates issue and opens PR
        ↓
Metrics + issue comment
```

## Repository under remediation

```text
https://github.com/devin-dridge/superset
```

## Local setup

Copy the environment example:

```bash
cp .env.example .env
```

For a safe local demo, keep:

```text
DRY_RUN=true
```

Then run:

```bash
docker compose up --build
```

Health check:

```bash
curl http://localhost:8000/health
```

## Simulate the workflow locally

In another terminal:

```bash
python scripts/simulate_event.py --issue-number 1
```

Then inspect task tracking:

```bash
curl http://localhost:8000/tasks
curl http://localhost:8000/metrics
```

## Run against Devin

Set these in `.env`:

```text
DRY_RUN=false
DEVIN_API_KEY=...
DEVIN_ORG_ID=...
GITHUB_TOKEN=...
GITHUB_REPO=devin-dridge/superset
```

Then restart:

```bash
docker compose up --build
```

## GitHub Action trigger

Add this secret to the Superset fork:

```text
REMEDIATION_WEBHOOK_URL
```

For local testing, expose the container with ngrok:

```bash
ngrok http 8000
```

Use:

```text
https://YOUR_NGROK_URL/webhook/github
```

Then create or label a GitHub issue with:

```text
devin-remediate
```

The GitHub Action will call the orchestrator.



## Observability

The service exposes:

```text
GET /metrics
GET /tasks
```

These show:
- total tasks
- sessions started
- PRs recorded
- failures
- latest tasks

## Notes

This is intentionally narrow:
- no queue
- no frontend
- no unnecessary distributed infrastructure

The goal is to show a clean event-driven control plane where Devin is the execution primitive.
