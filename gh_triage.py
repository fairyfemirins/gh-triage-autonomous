#!/usr/bin/env python3
"""
Autonomous GitHub Issue Triage CLI

Features:
- Auto-label issues (bug, enhancement, question) using keyword matching.
- Auto-assign issues based on historical activity.
- Auto-respond to common issue types.

Usage:
  python3 gh_triage.py --repo owner/repo [--dry-run]
"""

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from typing import Dict, List, Optional


# Keywords for auto-labeling
LABEL_KEYWORDS = {
    "bug": ["bug", "error", "crash", "fix", "broken"],
    "enhancement": ["feature", "improve", "add", "request"],
    "question": ["how", "why", "what", "help", "?"],
}


def run_gh_command(cmd: List[str]) -> str:
    """Run a gh CLI command and return its output."""
    result = subprocess.run(
        ["gh"] + cmd, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        print(f"Error running command: {' '.join(cmd)}", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        sys.exit(1)
    return result.stdout.strip()


def get_open_issues(repo: str) -> List[Dict]:
    """Fetch open issues from a GitHub repository."""
    output = run_gh_command([
        "issue", "list", "--repo", repo, "--state", "open", "--json", "number,title,body,assignees"
    ])
    return json.loads(output)


def get_contributor_activity(repo: str) -> Dict[str, int]:
    """Get contributor activity (number of comments per contributor)."""
    output = run_gh_command([
        "issue", "list", "--repo", repo, "--state", "all", "--json", "comments"
    ])
    issues = json.loads(output)
    activity = defaultdict(int)
    for issue in issues:
        for comment in issue.get("comments", []):
            author = comment.get("author", {}).get("login")
            if author:
                activity[author] += 1
    return activity


def assign_issue(repo: str, issue_number: int, assignee: str, dry_run: bool = False) -> None:
    """Assign an issue to a contributor."""
    if dry_run:
        print(f"[DRY RUN] Would assign issue #{issue_number} to @{assignee}")
        return
    run_gh_command([
        "issue", "edit", str(issue_number), "--repo", repo, "--add-assignee", assignee
    ])


def label_issue(repo: str, issue_number: int, label: str, dry_run: bool = False) -> None:
    """Label an issue."""
    if dry_run:
        print(f"[DRY RUN] Would add label '{label}' to issue #{issue_number}")
        return
    run_gh_command([
        "issue", "edit", str(issue_number), "--repo", repo, "--add-label", label
    ])


def respond_to_issue(repo: str, issue_number: int, response: str, dry_run: bool = False) -> None:
    """Post a response to an issue."""
    if dry_run:
        print(f"[DRY RUN] Would respond to issue #{issue_number}: {response}")
        return
    run_gh_command([
        "issue", "comment", str(issue_number), "--repo", repo, "--body", response
    ])


def auto_label_issue(title: str, body: str) -> Optional[str]:
    """Auto-label an issue based on keywords."""
    text = f"{title} {body}".lower()
    for label, keywords in LABEL_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return label
    return None


def auto_assign_issue(activity: Dict[str, int], assignees: List[Dict]) -> Optional[str]:
    """Auto-assign an issue based on contributor activity."""
    if not activity:
        return None
    # Filter out already assigned contributors
    active_contributors = set(activity.keys())
    assigned_contributors = {a.get("login") for a in assignees if a.get("login")}
    available_contributors = active_contributors - assigned_contributors
    if not available_contributors:
        return None
    # Assign to the most active contributor
    return max(available_contributors, key=lambda c: activity[c])


def auto_respond_to_issue(label: Optional[str]) -> Optional[str]:
    """Auto-generate a response based on the issue label."""
    responses = {
        "bug": "Thanks for reporting this! We'll investigate as soon as possible.",
        "enhancement": "Thanks for the suggestion! We'll review it for future updates.",
        "question": "Thanks for reaching out! We'll get back to you soon.",
    }
    return responses.get(label)


def main():
    parser = argparse.ArgumentParser(description="Autonomous GitHub Issue Triage CLI")
    parser.add_argument("--repo", required=True, help="GitHub repository (e.g., owner/repo)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate actions without making changes")
    args = parser.parse_args()

    issues = get_open_issues(args.repo)
    activity = get_contributor_activity(args.repo)

    for issue in issues:
        issue_number = issue["number"]
        title = issue["title"]
        body = issue.get("body", "")
        assignees = issue.get("assignees", [])

        # Auto-label
        label = auto_label_issue(title, body)
        if label:
            label_issue(args.repo, issue_number, label, args.dry_run)

        # Auto-assign
        assignee = auto_assign_issue(activity, assignees)
        if assignee:
            assign_issue(args.repo, issue_number, assignee, args.dry_run)

        # Auto-respond
        response = auto_respond_to_issue(label)
        if response:
            respond_to_issue(args.repo, issue_number, response, args.dry_run)


if __name__ == "__main__":
    main()