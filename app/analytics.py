"""Pure analytics over GitHub API payloads. No I/O here - easy to test."""
from collections import Counter
from datetime import datetime, timedelta, timezone


def _parse_ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def language_breakdown(repos):
    """Count of own (non-fork) repos by primary language."""
    counts = Counter(r["language"] or "Other" for r in repos if not r.get("fork"))
    total = sum(counts.values())
    items = [
        {"language": lang, "repos": n, "share": round(n / total * 100, 1) if total else 0}
        for lang, n in counts.most_common()
    ]
    return {"items": items, "own_repos_counted": total}


def top_repos(repos, limit=6):
    own = [r for r in repos if not r.get("fork")]
    own.sort(key=lambda r: (r.get("stargazers_count", 0), r.get("forks_count", 0)), reverse=True)
    return [
        {
            "name": r["name"],
            "url": r["html_url"],
            "description": r.get("description") or "",
            "language": r.get("language") or "Other",
            "stars": r.get("stargazers_count", 0),
            "forks": r.get("forks_count", 0),
            "open_issues": r.get("open_issues_count", 0),
            "updated_at": r.get("updated_at"),
        }
        for r in own[:limit]
    ]


def summary_stats(profile, repos):
    own = [r for r in repos if not r.get("fork")]
    created = _parse_ts(profile["created_at"])
    return {
        "total_stars": sum(r.get("stargazers_count", 0) for r in own),
        "total_forks": sum(r.get("forks_count", 0) for r in own),
        "own_repos": len(own),
        "public_repos": profile.get("public_repos", 0),
        "followers": profile.get("followers", 0),
        "following": profile.get("following", 0),
        "account_age_days": (datetime.now(timezone.utc) - created).days,
    }


def activity_summary(events, now=None):
    """Analytics over public events.

    GitHub only serves public events from roughly the last 90 days
    (max 300 events), so every figure here describes that window only.
    """
    now = now or datetime.now(timezone.utc)
    dates = [_parse_ts(e["created_at"]) for e in events]
    by_type = Counter(e["type"] for e in events)

    today = now.date()
    per_day = Counter(d.date() for d in dates)
    last_30 = []
    for i in range(29, -1, -1):
        day = today - timedelta(days=i)
        last_30.append({"date": day.isoformat(), "events": per_day.get(day, 0)})

    weekday_counts = Counter(d.strftime("%A") for d in dates)
    most_active_weekday = weekday_counts.most_common(1)[0][0] if weekday_counts else None

    active_days = set(per_day)
    streak = 0
    cursor = today
    if cursor not in active_days:
        cursor = today - timedelta(days=1)
    while cursor in active_days:
        streak += 1
        cursor -= timedelta(days=1)

    window_start = min(d.date() for d in dates).isoformat() if dates else None
    return {
        "total_events": len(events),
        "active_days": len(active_days),
        "current_streak_days": streak,
        "most_active_weekday": most_active_weekday,
        "by_type": dict(by_type.most_common()),
        "last_30_days": last_30,
        "window_start": window_start,
        "window_note": "Based on public events from roughly the last 90 days (dates in UTC) - the only window GitHub exposes. New pushes can take a few minutes to appear.",
    }


def build_report(client, username):
    profile = client.get_user(username)
    repos = client.get_repos(username)
    try:
        events = client.get_events(username)
    except Exception:
        events = []
    return {
        "profile": {
            "login": profile["login"],
            "name": profile.get("name"),
            "avatar_url": profile.get("avatar_url"),
            "bio": profile.get("bio"),
            "url": profile.get("html_url"),
            "created_at": profile.get("created_at"),
            "location": profile.get("location"),
        },
        "summary": summary_stats(profile, repos),
        "languages": language_breakdown(repos),
        "top_repos": top_repos(repos),
        "activity": activity_summary(events),
    }
