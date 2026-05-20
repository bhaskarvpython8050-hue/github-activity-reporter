# GitHub Activity Tracker

A Python program to analyze GitHub user activity and identify their most active repositories.

## Overview

This tool accesses GitHub's public API to:
1. Fetch a user's recent activity events
2. Calculate the 3 most common event types per repository
3. Identify which repositories the user owns
4. Generate activity reports

## Acceptance Criteria (JIRA-123)

✅ Access GitHub's public API for a user  
✅ For each repo the user has contributed to recently:
  - Find their 3 most common event types
  - Flag any repos that the user owns

## Installation

Python 3.6+ required.

```bash
pip install -r requirements.txt
```

## Usage

```bash
python activity_tracker.py <github_username>
```

### Example

```bash
python activity_tracker.py ge0ffrey
```

This will:
1. Fetch the user's recent events
2. Print a formatted report to stdout
3. Save detailed data to `<username>_activity.json`

## Output

### Console Report
```
================================================================================
GitHub Activity Report for: ge0ffrey
================================================================================

Repository: owner/repo-name [OWNED BY USER]
  Total Events: 42
  Top 3 Event Types:
    - PushEvent: 25
    - PullRequestEvent: 12
    - IssueCommentEvent: 5
```

### JSON Output
Detailed report saved as `{username}_activity.json` with structured data for programmatic consumption.

## Implementation Details

- **Language**: Python 3
- **Dependencies**: requests (HTTP library)
- **API**: GitHub Events REST API v3
- **No authentication required** for public data

### Key Features

- Handles pagination automatically
- Aggregates events by repository
- Identifies repositories owned by the user
- Graceful error handling with informative messages
- Type hints for code clarity
- No external authentication required (public API)

## Limitations

- GitHub public API returns only the ~300 most recent events per user
- Unauthenticated requests limited to 60/hour
- Event data includes only public activity

## Files

- `activity_tracker.py` - Main program
- `requirements.txt` - Python dependencies
- `questions.txt` - Clarifying questions for the product team
- `choices.txt` - Technical decision documentation
- `README.md` - This file

## Notes

For more information about GitHub event types, see the [GitHub Events API documentation](https://docs.github.com/en/developers/webhooks-and-events/webhooks/about-webhooks).
