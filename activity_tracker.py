#!/usr/bin/env python3
"""
GitHub Activity Tracker - JIRA-123

This module fetches GitHub public events for a user and analyzes their activity
across repositories they've contributed to.
"""

import requests
from collections import defaultdict, Counter
from dataclasses import dataclass
from typing import Dict, List, Set, Optional
import json

# GitHub API base URL
GITHUB_API_BASE = "https://api.github.com"


@dataclass
class EventStats:
    """Statistics for events in a repository."""
    repo_name: str
    repo_owner: str
    event_type_counts: Counter
    total_events: int
    is_owned_by_user: bool

    def get_top_3_events(self) -> List[tuple]:
        """Return the 3 most common event types."""
        return self.event_type_counts.most_common(3)


class GitHubActivityTracker:
    """Fetches and analyzes GitHub user activity."""

    def __init__(self, username: str, per_page: int = 100):
        """
        Initialize the tracker.
        
        Args:
            username: GitHub username to track
            per_page: Number of events per page (max 300 for GitHub API)
        """
        self.username = username
        self.per_page = min(per_page, 300)
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github.v3+json"
        })

    def _fetch_user_events(self, page: int = 1) -> Optional[List[Dict]]:
        """
        Fetch user events from GitHub API.
        
        Args:
            page: Pagination page number
            
        Returns:
            List of events or None if request fails
        """
        url = f"{GITHUB_API_BASE}/users/{self.username}/events"
        params = {
            "per_page": self.per_page,
            "page": page
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching events: {e}")
            return None

    def _fetch_user_info(self) -> Optional[Dict]:
        """
        Fetch user information to determine which repos they own.
        
        Returns:
            User info dictionary or None if request fails
        """
        url = f"{GITHUB_API_BASE}/users/{self.username}"
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Error fetching user info: {e}")
            return None

    def _get_owned_repos(self, user_info: Dict) -> Set[str]:
        """
        Fetch the set of repositories owned by the user.
        
        Args:
            user_info: User information dictionary
            
        Returns:
            Set of repo full names (owner/repo) that the user owns
        """
        login = user_info.get("login")
        if not login:
            return set()
        
        owned_repos = set()
        page = 1
        
        while True:
            url = f"{GITHUB_API_BASE}/users/{login}/repos"
            params = {
                "per_page": self.per_page,
                "page": page,
                "type": "owner"  # Only get repos owned by this user
            }
            
            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                repos = response.json()
                
                if not repos:
                    break
                
                for repo in repos:
                    owned_repos.add(repo["full_name"])
                
                page += 1
            except requests.RequestException as e:
                print(f"Error fetching owned repos: {e}")
                break
        
        return owned_repos

    def analyze_activity(self, max_pages: int = 10) -> Optional[Dict[str, EventStats]]:
        """
        Fetch and analyze user activity across repositories.
        
        Args:
            max_pages: Maximum number of pages to fetch (GitHub limits to ~300 most recent events)
            
        Returns:
            Dictionary mapping repo names to EventStats, or None if analysis fails
        """
        # Get user info first
        user_info = self._fetch_user_info()
        if not user_info:
            print(f"Failed to fetch user info for {self.username}")
            return None
        
        # Get owned repos
        owned_repos = self._get_owned_repos(user_info)
        print(f"User owns {len(owned_repos)} repositories")
        
        # Aggregate events by repository
        repo_events = defaultdict(lambda: defaultdict(int))
        repo_info = {}  # Store repo owner info
        
        # Fetch events from multiple pages
        for page in range(1, max_pages + 1):
            events = self._fetch_user_events(page=page)
            
            if not events:
                break
            
            if len(events) == 0:
                break
            
            for event in events:
                repo_name = event.get("repo", {}).get("name")
                event_type = event.get("type")
                
                if repo_name and event_type:
                    repo_events[repo_name][event_type] += 1
                    
                    # Store repo info if not already stored
                    if repo_name not in repo_info:
                        repo_data = event.get("repo", {})
                        repo_info[repo_name] = {
                            "full_name": repo_data.get("name"),
                            "owner": repo_name.split("/")[0] if "/" in repo_name else "unknown"
                        }
        
        # Build results
        results = {}
        for repo_name, event_counts in repo_events.items():
            owner = repo_info.get(repo_name, {}).get("owner", "unknown")
            is_owned = repo_name in owned_repos
            
            event_counter = Counter(event_counts)
            results[repo_name] = EventStats(
                repo_name=repo_name,
                repo_owner=owner,
                event_type_counts=event_counter,
                total_events=sum(event_counts.values()),
                is_owned_by_user=is_owned
            )
        
        return results

    def print_report(self, stats: Dict[str, EventStats]) -> None:
        """
        Print a formatted report of the activity analysis.
        
        Args:
            stats: Dictionary of EventStats from analyze_activity
        """
        if not stats:
            print("No activity data to display")
            return
        
        print(f"\n{'='*80}")
        print(f"GitHub Activity Report for: {self.username}")
        print(f"{'='*80}\n")
        
        # Sort by total events (most active first)
        sorted_repos = sorted(stats.items(), 
                             key=lambda x: x[1].total_events, 
                             reverse=True)
        
        for repo_name, stats_obj in sorted_repos:
            owner_flag = " [OWNED BY USER]" if stats_obj.is_owned_by_user else ""
            print(f"Repository: {repo_name}{owner_flag}")
            print(f"  Total Events: {stats_obj.total_events}")
            print(f"  Top 3 Event Types:")
            
            for event_type, count in stats_obj.get_top_3_events():
                print(f"    - {event_type}: {count}")
            
            print()


def main():
    """Main entry point."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python activity_tracker.py <github_username>")
        print("Example: python activity_tracker.py ge0ffrey")
        sys.exit(1)
    
    username = sys.argv[1]
    
    tracker = GitHubActivityTracker(username)
    stats = tracker.analyze_activity(max_pages=10)
    
    if stats:
        tracker.print_report(stats)
        
        # Optionally output as JSON
        json_output = {}
        for repo_name, stat in stats.items():
            json_output[repo_name] = {
                "owner": stat.repo_owner,
                "total_events": stat.total_events,
                "is_owned_by_user": stat.is_owned_by_user,
                "top_3_events": [
                    {"type": event_type, "count": count}
                    for event_type, count in stat.get_top_3_events()
                ]
            }
        
        with open(f"{username}_activity.json", "w") as f:
            json.dump(json_output, f, indent=2)
        print(f"\nDetailed report saved to: {username}_activity.json")
    else:
        print(f"Failed to analyze activity for {username}")
        sys.exit(1)


if __name__ == "__main__":
    main()
