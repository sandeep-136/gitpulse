from datetime import datetime, timedelta, timezone

from app.analytics import (
    activity_summary,
    language_breakdown,
    summary_stats,
    top_repos,
)
from tests.fixtures import PROFILE, REPOS, make_events


def test_language_breakdown_excludes_forks():
    result = language_breakdown(REPOS)
    langs = {i["language"]: i["repos"] for i in result["items"]}
    assert langs == {"Python": 2, "JavaScript": 1, "Other": 1}
    assert result["own_repos_counted"] == 4
    python = next(i for i in result["items"] if i["language"] == "Python")
    assert python["share"] == 50.0


def test_top_repos_sorted_by_stars_and_excludes_forks():
    tops = top_repos(REPOS, limit=3)
    assert [r["name"] for r in tops] == ["beta", "alpha", "gamma"]
    assert all(r["name"] != "forked-thing" for r in tops)
    assert tops[0]["stars"] == 25


def test_summary_stats():
    stats = summary_stats(PROFILE, REPOS)
    assert stats["total_stars"] == 40
    assert stats["total_forks"] == 8
    assert stats["own_repos"] == 4
    assert stats["followers"] == 12
    assert stats["account_age_days"] > 600


def test_activity_empty_events():
    result = activity_summary([])
    assert result["total_events"] == 0
    assert result["active_days"] == 0
    assert result["current_streak_days"] == 0
    assert result["most_active_weekday"] is None
    assert len(result["last_30_days"]) == 30


def test_activity_streak_and_counts():
    now = datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)
    events = make_events([
        (now - timedelta(days=0), "PushEvent"),
        (now - timedelta(days=1), "PushEvent"),
        (now - timedelta(days=1), "PullRequestEvent"),
        (now - timedelta(days=2), "IssuesEvent"),
        (now - timedelta(days=10), "PushEvent"),
    ])
    result = activity_summary(events, now=now)
    assert result["total_events"] == 5
    assert result["active_days"] == 4
    assert result["current_streak_days"] == 3
    assert result["by_type"] == {"PushEvent": 3, "PullRequestEvent": 1, "IssuesEvent": 1}
    assert result["most_active_weekday"] is not None
    day_map = {d["date"]: d["events"] for d in result["last_30_days"]}
    assert day_map[(now - timedelta(days=1)).date().isoformat()] == 2
    assert day_map[(now - timedelta(days=5)).date().isoformat()] == 0


def test_activity_streak_allows_today_silent():
    now = datetime(2026, 11, 27, 15, 0, tzinfo=timezone.utc)
    events = make_events([
        (now - timedelta(days=1), "PushEvent"),
        (now - timedelta(days=2), "PushEvent"),
    ])
    result = activity_summary(events, now=now)
    assert result["current_streak_days"] == 2
