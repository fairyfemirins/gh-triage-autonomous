# Autonomous GitHub Issue Triage CLI

A **fully autonomous** CLI tool for triaging GitHub issues. Labels, assigns, and responds to issues **without human intervention**.

## Features
- **Auto-Labeling**: Labels issues (`bug`, `enhancement`, `question`) using keyword matching.
- **Auto-Assignment**: Assigns issues to the most active contributor.
- **Auto-Responses**: Posts responses to common issue types.

## Why?
- **Saves Time**: Automate repetitive triage tasks.
- **No Alternatives**: Existing tools (`tj/triage`, `samcoe/gh-triage`) require **manual intervention**.
- **Lightweight**: Uses `gh CLI` + `Python` (no heavy dependencies).

## Installation
```bash
pip install gh
gh auth login
git clone https://github.com/femirins/gh-triage-autonomous.git
cd gh-triage-autonomous
```

## Usage
```bash
# Dry run (simulate actions)
python3 gh_triage.py --repo owner/repo --dry-run

# Live run (make changes)
python3 gh_triage.py --repo owner/repo
```

## Technical Architecture
- **Input**: GitHub issues (fetched via `gh CLI`).
- **Processing**: Keyword matching + contributor activity analysis.
- **Output**: Labels, assignments, and responses (posted via `gh CLI`).

## Limitations
- **Keyword-Based**: Auto-labeling relies on simple keyword matching (no ML).
- **GitHub API**: Requires `gh CLI` and GitHub access.

## License
MIT