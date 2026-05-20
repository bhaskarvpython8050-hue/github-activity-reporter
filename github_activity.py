#!/usr/bin/env python3
"""GitHub public activity reporter.

Fetches a user's public GitHub events and summarizes recent activity by repository.
"""

from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple
import argparse
import httpx

GITHUB_EVENTS_URL = "https://api.github.com/users/{username}/events/public"

CATEGORY_LABELS = {
    "commits": "Commits",
    "pull_requests": "Pull Requests",
    "comments": "Comments",
    "merges": "Merges",
    "issues": "Issues",
    "forks": "Forks",
    "deployments": "Deployments",
    "other": "Other Activity",
}


@dataclass
class RepoActivity:
    repo_name: str
    owned: bool
    category_counts: Counter

    def top_event_categories(self, top_n: int = 3) -> List[Tuple[str, int]]:
        return sorted(
            self.category_counts.items(),
            key=lambda item: (-item[1], item[0]),
        )[:top_n]


class GitHubActivityError(Exception):
    pass


def fetch_user_events(username: str, max_events: int = 100) -> List[dict]:
    url = GITHUB_EVENTS_URL.format(username=username)
    params = {"per_page": min(max_events, 100)}
    try:
        response = httpx.get(url, timeout=10.0)
    except httpx.RequestError as exc:
        raise GitHubActivityError(f"Network error while fetching events: {exc}") from exc

    if response.status_code == 404:
        raise GitHubActivityError(f"GitHub user not found: {username}")
    if response.status_code == 403:
        message = response.json().get("message", "Forbidden")
        raise GitHubActivityError(
            f"GitHub API rate limit or access issue: {message}. "
            "Try again later or add authentication if you need more requests."
        )
    if response.status_code != 200:
        raise GitHubActivityError(
            f"Unexpected GitHub response: {response.status_code} - {response.text}"
        )

    events = response.json()
    if not isinstance(events, list):
        raise GitHubActivityError("Unexpected response format from GitHub API")

    return events[:max_events]


def categorize_event(event: dict) -> str:
    event_type = event.get("type", "Unknown")
    payload = event.get("payload", {})

    if event_type == "PushEvent":
        return "commits"
    if event_type == "PullRequestEvent":
        pr = payload.get("pull_request", {})
        if payload.get("action") == "closed" and pr.get("merged"):
            return "merges"
        return "pull_requests"
    if event_type in {"PullRequestReviewEvent", "PullRequestReviewCommentEvent", "IssueCommentEvent", "CommitCommentEvent"}:
        return "comments"
    if event_type == "IssuesEvent":
        return "issues"
    if event_type == "ForkEvent":
        return "forks"
    if event_type == "DeploymentEvent":
        return "deployments"
    return "other"


def get_repo_activity(events: Iterable[dict], username: str) -> Dict[str, RepoActivity]:
    username_lower = username.lower()
    repos: Dict[str, RepoActivity] = {}

    for event in events:
        repo_info = event.get("repo") or {}
        full_name = repo_info.get("name")
        if not full_name:
            continue

        owner, _, repo = full_name.partition("/")
        owned = owner.lower() == username_lower
        category = categorize_event(event)
        count = 1

        if full_name not in repos:
            repos[full_name] = RepoActivity(repo_name=full_name, owned=owned, category_counts=Counter())

        repos[full_name].owned = repos[full_name].owned or owned
        repos[full_name].category_counts[category] += count

    return repos


def format_repo_summary(repo_activity: RepoActivity) -> str:
    top = repo_activity.top_event_categories()
    parts = [f"{CATEGORY_LABELS.get(name, name)}: {count}" for name, count in top]
    owned_flag = "(owner)" if repo_activity.owned else ""
    return f"{repo_activity.repo_name} {owned_flag}\n  Top recent activity: {', '.join(parts)}"


def print_activity_summary(repo_activities: Dict[str, RepoActivity]) -> None:
    if not repo_activities:
        print("No recent public activity found for this user.")
        return

    for repo_name in sorted(repo_activities.keys()):
        print(format_repo_summary(repo_activities[repo_name]))
        print()


def run(username: str, max_events: int = 100) -> int:
    events = fetch_user_events(username, max_events=max_events)
    repo_activities = get_repo_activity(events, username)
    print_activity_summary(repo_activities)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Summarize a GitHub user's recent public activity by repository."
    )
    parser.add_argument("username", help="GitHub username to inspect")
    parser.add_argument(
        "--max-events",
        type=int,
        default=100,
        help="Maximum number of public events to fetch (default: 100)",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return run(args.username, max_events=args.max_events)
    except GitHubActivityError as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
