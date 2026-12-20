#!/usr/bin/env python3
"""List the open pull requests that are waiting for a contributor vote, for the website.

Run by the Maintain action with GITHUB_TOKEN (read only here) and GITHUB_REPOSITORY.
A pull request waits for a vote while the vote counter's "Contributor vote" status
on its newest commit is pending. Writes docs/open-votes.json: number, title, the
address of its Files changed tab (where Review changes > Approve is) and what it
still needs. Without a token this leaves the file as it is.
"""
import json
import os
import sys
import urllib.error
import urllib.request

from commons import ROOT

API = "https://api.github.com"
CONTEXT = "Contributor vote"
OUT = ROOT / "docs" / "open-votes.json"


def get(path, token):
    req = urllib.request.Request(API + path)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


def waiting(pulls, status_of):
    """[{number, title, url, needs}] for open, non-draft pull requests whose vote status is pending."""
    out = []
    for pr in pulls:
        if pr.get("draft") or pr.get("state", "open") != "open":
            continue
        vote = next((s for s in status_of(pr["head"]["sha"]) if s.get("context") == CONTEXT), None)
        if not vote or vote.get("state") != "pending":
            continue
        out.append({"number": pr["number"], "title": pr.get("title", "")[:200],
                    "url": pr["html_url"] + "/files", "needs": (vote.get("description") or "")[:140]})
    return sorted(out, key=lambda p: p["number"])


def main():
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "")
    if not token or "/" not in repo:
        print("no GITHUB_TOKEN or GITHUB_REPOSITORY: open votes left as they are")
        return
    try:
        pulls = get(f"/repos/{repo}/pulls?state=open&per_page=100", token)
        items = waiting(pulls, lambda sha: get(f"/repos/{repo}/commits/{sha}/status", token).get("statuses", []))
    except (urllib.error.URLError, KeyError, TypeError) as e:
        print(f"::warning::could not list open votes: {e}")
        return
    text = json.dumps({"pull_requests": items}, indent=1) + "\n"
    if not OUT.is_file() or OUT.read_text(encoding="utf-8") != text:
        OUT.write_text(text, encoding="utf-8")
    print(f"{len(items)} pull request(s) waiting for a vote")


if __name__ == "__main__":
    sys.exit(main())
