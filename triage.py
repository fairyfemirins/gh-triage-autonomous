import argparse
import requests
import yaml
import os
from typing import Dict, List

# Load config
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# GitHub API
GITHUB_API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "Authorization": f"token {os.getenv('GITHUB_TOKEN')}"
}

def label_issue(title: str, body: str) -> str:
    """Label issue based on keywords."""
    text = f"{title} {body}".lower()
    for label, keywords in config['label_keywords'].items():
        if any(keyword in text for keyword in keywords):
            return label
    return "question"

def assign_issue(repo: str) -> str:
    """Assign issue based on historical activity."""
    # Fetch recent issues to determine active contributors
    url = f"{GITHUB_API}/repos/{repo}/issues?state=all&per_page=100"
    response = requests.get(url, headers=HEADERS)
    contributors = {}
    
    for issue in response.json():
        if 'pull_request' not in issue:
            user = issue.get('user', {}).get('login')
            contributors[user] = contributors.get(user, 0) + 1
    
    # Assign to most active contributor
    for rule in config['assignment_rules']:
        if contributors.get(rule['contributor'], 0) >= rule['activity_threshold']:
            return rule['contributor']
    return ""

def respond_to_issue(repo: str, issue_number: int, label: str) -> None:
    """Post templated response."""
    template = config['response_templates'].get(label, "Thanks for your feedback!")
    url = f"{GITHUB_API}/repos/{repo}/issues/{issue_number}/comments"
    data = {"body": template}
    requests.post(url, headers=HEADERS, json=data)

def triage_issues(repo: str) -> None:
    """Triage all open issues."""
    url = f"{GITHUB_API}/repos/{repo}/issues?state=open"
    response = requests.get(url, headers=HEADERS)
    
    for issue in response.json():
        if 'pull_request' not in issue:
            issue_number = issue['number']
            title = issue['title']
            body = issue.get('body', '')
            
            # Label
            label = label_issue(title, body)
            requests.post(
                f"{GITHUB_API}/repos/{repo}/issues/{issue_number}/labels",
                headers=HEADERS,
                json={"labels": [label]}
            )
            
            # Assign
            assignee = assign_issue(repo)
            if assignee:
                requests.patch(
                    f"{GITHUB_API}/repos/{repo}/issues/{issue_number}",
                    headers=HEADERS,
                    json={"assignees": [assignee]}
                )
            
            # Respond
            respond_to_issue(repo, issue_number, label)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, help="GitHub repo (owner/repo)")
    args = parser.parse_args()
    triage_issues(args.repo)