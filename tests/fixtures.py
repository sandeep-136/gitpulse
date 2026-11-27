"""Sample GitHub API payloads used across tests. Fictional data only."""

PROFILE = {
    "login": "octodev",
    "name": "Octo Dev",
    "avatar_url": "https://avatars.example/u/1",
    "bio": "Builder of sample things",
    "html_url": "https://github.com/octodev",
    "created_at": "2024-01-15T10:00:00Z",
    "location": "Bengaluru",
    "public_repos": 5,
    "followers": 12,
    "following": 8,
}

REPOS = [
    {
        "name": "alpha", "fork": False, "language": "Python",
        "stargazers_count": 10, "forks_count": 2, "open_issues_count": 1,
        "description": "Alpha project", "html_url": "https://github.com/octodev/alpha",
        "updated_at": "2026-11-20T08:00:00Z",
    },
    {
        "name": "beta", "fork": False, "language": "Python",
        "stargazers_count": 25, "forks_count": 5, "open_issues_count": 0,
        "description": "Beta project", "html_url": "https://github.com/octodev/beta",
        "updated_at": "2026-11-25T08:00:00Z",
    },
    {
        "name": "gamma", "fork": False, "language": "JavaScript",
        "stargazers_count": 4, "forks_count": 1, "open_issues_count": 3,
        "description": "", "html_url": "https://github.com/octodev/gamma",
        "updated_at": "2026-11-26T08:00:00Z",
    },
    {
        "name": "forked-thing", "fork": True, "language": "Go",
        "stargazers_count": 0, "forks_count": 0, "open_issues_count": 0,
        "description": "A fork", "html_url": "https://github.com/octodev/forked-thing",
        "updated_at": "2026-10-01T08:00:00Z",
    },
    {
        "name": "delta", "fork": False, "language": None,
        "stargazers_count": 1, "forks_count": 0, "open_issues_count": 0,
        "description": None, "html_url": "https://github.com/octodev/delta",
        "updated_at": "2026-11-01T08:00:00Z",
    },
]


def make_events(dates_types):
    return [
        {"type": t, "created_at": d.strftime("%Y-%m-%dT%H:%M:%SZ")}
        for d, t in dates_types
    ]
