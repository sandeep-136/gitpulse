# GitPulse

Real analytics for any public GitHub profile. Enter a username and GitPulse builds a live report from the official GitHub REST API: language mix, top repositories, recent activity, streaks, and account stats.

**Live demo:** https://gitpulse-mpgw.onrender.com


![GitPulse report on mobile](docs/mobile-report.png)

## Features

- **Profile summary** - name, bio, avatar, followers, account age
- **Language breakdown** - primary language across all own (non-fork) repositories, with share percentages
- **Top repositories** - ranked by stars, with forks, open issues, language and last update
- **Activity analytics** - events per day for the last 30 days, event-type breakdown, most active weekday, current daily streak
- **Honest data windows** - activity figures are labeled as covering roughly the last 90 days, the only window GitHub's public events API exposes
- **Rate-limit aware** - full reports are cached in SQLite for 30 minutes, and the UI explains exactly when GitHub's unauthenticated quota resets

## Tech stack

- **Backend:** Python, FastAPI
- **Data:** GitHub REST API (public data, unauthenticated), SQLite TTL cache
- **Frontend:** Mobile-first HTML/CSS/vanilla JS, hand-rolled SVG charts (no JS frameworks or CDN dependencies)
- **Tests:** pytest (13 tests: analytics logic, API behavior, cache TTL, error paths)

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# open http://localhost:8000
```

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## API

| Endpoint | Description |
| --- | --- |
| `GET /api/health` | Service health |
| `GET /api/analyze/{username}` | Full analytics report for a public GitHub user |

Error responses are explicit: `404` for unknown users, `503` with the quota reset time when GitHub rate-limits the service, `502` when GitHub is unreachable.

---

A project by Sandeep Sagar
