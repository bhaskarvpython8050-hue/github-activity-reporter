from collections import Counter

from github_activity import categorize_event, get_repo_activity, RepoActivity


def make_event(event_type, repo_name, payload=None):
    return {
        "type": event_type,
        "repo": {"name": repo_name},
        "payload": payload or {},
    }


def test_categorize_event_push_event():
    assert categorize_event(make_event("PushEvent", "ge0ffrey/hello")) == "commits"


def test_categorize_event_pull_request_event():
    assert categorize_event(make_event("PullRequestEvent", "ge0ffrey/hello", {"action": "opened"})) == "pull_requests"
    assert categorize_event(make_event("PullRequestEvent", "ge0ffrey/hello", {"action": "closed", "pull_request": {"merged": True}})) == "merges"


def test_categorize_event_comment_events():
    assert categorize_event(make_event("IssueCommentEvent", "ge0ffrey/hello")) == "comments"
    assert categorize_event(make_event("PullRequestReviewCommentEvent", "ge0ffrey/hello")) == "comments"


def test_get_repo_activity_aggregates_categories_and_owner_flag():
    events = [
        make_event("PushEvent", "ge0ffrey/project"),
        make_event("PullRequestEvent", "ge0ffrey/project", {"action": "opened"}),
        make_event("PullRequestEvent", "otheruser/project", {"action": "closed", "pull_request": {"merged": True}}),
        make_event("IssueCommentEvent", "otheruser/project"),
    ]

    activity = get_repo_activity(events, "ge0ffrey")
    assert "ge0ffrey/project" in activity
    assert activity["ge0ffrey/project"].owned is True
    assert activity["ge0ffrey/project"].category_counts == Counter({"commits": 1, "pull_requests": 1})

    assert "otheruser/project" in activity
    assert activity["otheruser/project"].owned is False
    assert activity["otheruser/project"].category_counts == Counter({"merges": 1, "comments": 1})


def test_repo_activity_top_event_categories():
    repo_activity = RepoActivity(
        repo_name="ge0ffrey/project",
        owned=True,
        category_counts=Counter({"commits": 4, "comments": 2, "pull_requests": 3, "other": 1}),
    )

    top = repo_activity.top_event_categories()
    assert top == [("commits", 4), ("pull_requests", 3), ("comments", 2)]
