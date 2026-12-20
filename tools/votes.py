#!/usr/bin/env python3
"""Open one issue per question, then count its 👍 votes into status/votes.json.

Needs GITHUB_TOKEN (issues: write) and GITHUB_REPOSITORY, which GitHub Actions
provides. An issue labelled `question` whose title starts with [P-NNNN] belongs
to that question. A closed issue marks the question closed. If the repository
has issues turned off, this prints a warning and leaves votes as they are.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

from commons import STATUS, load_json, numbered, question_of, save_json

API = "https://api.github.com"
LABEL = "question"
MAX_NEW = 40  # issues opened per run, to stay under GitHub's limits
LABELS = {
    LABEL: ("0e8a16", "A research question in the README priorities list"),
    "infra": ("5319e7", "Added by a passed contributor vote: lets a pull request change shared files"),
    "data-reviewed": ("d93f0b", "Owner only, never added by a vote: flagged files checked, no data"),
    "needs-data-review": ("e99695", "Adds or changes data: merges only after a contributor vote"),
    "idea": ("c5def5", "An idea from the idea form, waiting for the light check"),
    "review": ("bfd4f2", "A manuscript review from the review form, waiting to be filed"),
}


def call(method, path, token, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


def list_issues(repo, token):
    issues, page = [], 1
    while True:
        batch = call("GET", f"/repos/{repo}/issues?state=all&labels={LABEL}&per_page=100&page={page}", token)
        issues += [i for i in batch if "pull_request" not in i]
        if len(batch) < 100:
            return issues
        page += 1


def issue_body(pid, repo):
    return (f"Question **{pid}**, from [`priorities/{pid}.md`](https://github.com/{repo}/blob/main/priorities/{pid}.md).\n\n"
            "- **Vote:** press 👍 on this issue. One vote per account; votes order the README priorities list.\n"
            "- **Status:** comment `/claim` (working), `/park` or `/done` to show where your account stands, "
            "`/release` to come off. The list shows it as `account: status`. Anyone may join.\n"
            f"- **Work:** goes in your own folder, `projects/<your-github-name>/{pid}-<short-name>/`, "
            "starting with a pre-registration if it has one; several per account are fine.\n")


def sync(repo, token):
    for name, (color, desc) in LABELS.items():
        try:
            call("POST", f"/repos/{repo}/labels", token, {"name": name, "color": color, "description": desc})
        except urllib.error.HTTPError as e:
            if e.code == 410:
                print("::warning::Issues are turned off for this repository, so there is no voting yet.")
                return False
            if e.code != 422:  # 422: the label exists already
                raise
    by_pid = {}
    for i in list_issues(repo, token):
        t = i["title"]
        if t.startswith("[P-") and t[7:8] == "]":
            by_pid.setdefault(t[1:7], i)
    items, opened = {}, 0
    for pid, path in numbered().items():
        issue = by_pid.get(pid)
        if issue is None and opened < MAX_NEW:
            title = f"[{pid}] {question_of(path)}"[:250].replace("@", "@\u200b")
            try:
                issue = call("POST", f"/repos/{repo}/issues", token,
                             {"title": title, "body": issue_body(pid, repo), "labels": [LABEL]})
            except urllib.error.HTTPError as e:
                if e.code != 410:
                    raise
                print("::warning::Issues are turned off for this repository, so there is no voting yet.")
                return False
            opened += 1
            time.sleep(1)
        if issue is not None:
            items[pid] = {"issue": issue["number"], "votes": issue.get("reactions", {}).get("+1", 0),
                          "closed": issue["state"] == "closed"}
    save_json(STATUS / "votes.json", {"repo": repo, "items": items})
    print(f"{len(items)} questions with issues, {opened} opened now")
    return True


if __name__ == "__main__":
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        sys.exit("needs GITHUB_TOKEN and GITHUB_REPOSITORY")
    sync(repo, token)
