"""Thin GitHub REST API client with TTL caching.

Unauthenticated access: ~60 requests/hour per IP. Every report is cached
as a whole so repeat views do not burn the quota.
"""
import httpx

from .cache import TTLCache

USER_AGENT = "gitpulse-app"


class GitHubError(Exception):
    pass


class UserNotFound(GitHubError):
    pass


class RateLimited(GitHubError):
    def __init__(self, reset_at=None):
        self.reset_at = reset_at
        if reset_at:
            msg = f"GitHub API rate limit reached. It resets at {reset_at} UTC - try again then."
        else:
            msg = "GitHub API rate limit reached - try again in a few minutes."
        super().__init__(msg)


class GitHubClient:
    def __init__(self, base_url="https://api.github.com", cache=None, timeout=20):
        self.base_url = base_url.rstrip("/")
        self.cache = cache if cache is not None else TTLCache()
        self.timeout = timeout

    def _request(self, path):
        cached = self.cache.get(path)
        if cached is not None:
            return cached
        try:
            resp = httpx.get(
                f"{self.base_url}{path}",
                headers={"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT},
                timeout=self.timeout,
                follow_redirects=True,
            )
        except httpx.HTTPError as exc:
            raise GitHubError(f"Could not reach GitHub: {exc}") from exc
        if resp.status_code == 404:
            raise UserNotFound(path)
        remaining = resp.headers.get("X-RateLimit-Remaining")
        if resp.status_code in (403, 429) and (remaining == "0" or resp.status_code == 429):
            reset_at = resp.headers.get("X-RateLimit-Reset")
            if reset_at and reset_at.isdigit():
                import datetime

                reset_at = datetime.datetime.fromtimestamp(int(reset_at), datetime.timezone.utc).strftime(
                    "%H:%M"
                )
            else:
                reset_at = None
            raise RateLimited(reset_at)
        if resp.status_code >= 400:
            raise GitHubError(f"GitHub returned status {resp.status_code}")
        data = resp.json()
        self.cache.set(path, data)
        return data

    def get_user(self, username):
        return self._request(f"/users/{username}")

    def get_repos(self, username):
        return self._request(f"/users/{username}/repos?per_page=100&type=owner&sort=updated")

    def get_events(self, username, pages=3):
        events = []
        for page in range(1, pages + 1):
            chunk = self._request(f"/users/{username}/events/public?per_page=100&page={page}")
            if not chunk:
                break
            events.extend(chunk)
            if len(chunk) < 100:
                break
        return events
