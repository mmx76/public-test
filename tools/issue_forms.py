#!/usr/bin/env python3
"""Read idea and review submissions from GitHub issue forms.

The website's "share an idea" and "add a review" links open the forms in
.github/ISSUE_TEMPLATE/. Each form labels its issue (idea or review). The
Maintain action reads open issues with that label, files what passes the
checks, comments with the result and closes the issue.
"""
import os
import re

from votes import call

ATTACHMENT = re.compile(r"https://github\.com/user-attachments/|https://(user-images|private-user-images)\.githubusercontent\.com/",
                        re.I)


def parse(body):
    """{heading in lower case: answer} from an issue form's body ('### Heading' then the answer)."""
    out, key, lines = {}, None, []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^### (.+?)\s*$", line)
        if m:
            if key is not None:
                out[key] = "\n".join(lines).strip()
            key, lines = m.group(1).strip().lower(), []
        elif key is not None:
            lines.append(line)
    if key is not None:
        out[key] = "\n".join(lines).strip()
    out = {k: re.sub(r"<!--.*?-->", "", v, flags=re.S).strip() for k, v in out.items()}
    return {k: ("" if v == "_No response_" else v) for k, v in out.items()}


def open_issues(label):
    """Open issues with this label, oldest first, as (number, author login, parsed form), or [] without a token."""
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "")
    if not token or "/" not in repo:
        print(f"no GitHub token or repository; not reading {label} issues")
        return []
    out, page = [], 1
    while True:
        batch = call("GET", f"/repos/{repo}/issues?state=open&labels={label}&sort=created&direction=asc"
                            f"&per_page=100&page={page}", token)
        out += [(i["number"], (i.get("user") or {}).get("login", ""), parse(i.get("body")))
                for i in batch if "pull_request" not in i]
        if len(batch) < 100:
            return out
        page += 1


def close(number, comment):
    token, repo = os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"]
    call("POST", f"/repos/{repo}/issues/{number}/comments", token, {"body": comment})
    call("PATCH", f"/repos/{repo}/issues/{number}", token, {"state": "closed"})
