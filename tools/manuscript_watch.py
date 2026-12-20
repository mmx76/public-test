#!/usr/bin/env python3
"""Tell people signed on to a manuscript about each merged change to its text, and let them undo one.

  python3 tools/manuscript_watch.py notify --pr N        after pull request N merged: mention everyone
                                                          signed on to each manuscript whose text it changed
  python3 tools/manuscript_watch.py revert --pr N --by L  someone commented /revert on merged pull request N:
                                                          if L is signed on, push a branch that undoes it and
                                                          reply with a link that opens the pull request

The revert is a pull request like any other: whoever opens it is its author, and it goes through the same
checks and votes. Runs main's own copy of this file, in the base repository, and never runs a pull
request's code. Needs GITHUB_REPOSITORY and GH_TOKEN.
"""
import argparse
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse

import governance as gov

MARKER = "<!-- manuscript-watch -->"
TEXT = re.compile(r"^manuscripts/([^/]+)/manuscript\.md$")
REVERT = re.compile(r"^\s*/revert\b", re.I | re.M)


def changed_manuscripts(files):
    """Manuscripts whose text a pull request changed."""
    names = set()
    for f in files:
        for path in (f.get("filename", ""), f.get("previous_filename", "")):
            m = TEXT.match(path or "")
            if m:
                names.add(m.group(1))
    return sorted(names)


def signed_on(api, name):
    """Accounts with a people/<account>.md in the manuscript on main."""
    try:
        listing = api.get(f"/repos/{{repo}}/contents/manuscripts/{name}/people?ref=main")
    except urllib.error.HTTPError:
        return []
    return sorted(x["name"][:-3] for x in listing if x["name"].endswith(".md"))


def notice(names, people, author, number):
    """The comment that tells people signed on about a merged change, or "" if there's nobody to tell."""
    lines = [MARKER]
    told = False
    for name in names:
        who = [p for p in people.get(name, []) if p.lower() != (author or "").lower()]
        if who:
            told = True
            lines.append(f"Merged into the text of **{name}**: " + " ".join(f"@{p}" for p in who)
                         + ", you're told because you're signed on.")
    if not told:
        return ""
    lines += ["", "Anyone signed on can comment `/revert` here to open a pull request that undoes this change. "
              "The undo goes through the same checks and votes as any other edit."]
    return "\n".join(lines)


def notify(api, number):
    """Post the notice on a merged pull request, once."""
    pr = api.get(f"/repos/{{repo}}/pulls/{number}")
    if not pr.get("merged_at") and not pr.get("merged"):
        return ""
    names = changed_manuscripts(api.pages(f"/repos/{{repo}}/pulls/{number}/files"))
    if not names:
        return ""
    comments = api.pages(f"/repos/{{repo}}/issues/{number}/comments")
    if any(MARKER in (c.get("body") or "") for c in comments):
        return ""
    text = notice(names, {n: signed_on(api, n) for n in names}, (pr.get("user") or {}).get("login"), number)
    if text:
        api.call("POST", f"/repos/{{repo}}/issues/{number}/comments", {"body": text})
    return text


def git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def open_link(repo, number, branch):
    title = urllib.parse.quote(f"Undo #{number}")
    body = urllib.parse.quote(f"Undoes #{number}.\n\nWritten by: human")
    return f"https://github.com/{repo}/compare/main...{branch}?expand=1&title={title}&body={body}"


def revert(api, number, by, cwd="."):
    """Push a branch that undoes merged pull request `number`, if `by` is signed on; returns the reply."""
    pr = api.get(f"/repos/{{repo}}/pulls/{number}")
    if not pr.get("merged_at") and not pr.get("merged"):
        reply = f"@{by}: `/revert` works on a pull request after it has merged."
    else:
        names = changed_manuscripts(api.pages(f"/repos/{{repo}}/pulls/{number}/files"))
        allowed = [n for n in names if by.lower() in (p.lower() for p in signed_on(api, n))]
        if not names:
            reply = f"@{by}: `/revert` is for changes to a manuscript's text, and this pull request made none."
        elif not allowed:
            reply = (f"@{by}: only people signed on to {', '.join(names)} can use `/revert`. Anyone can still "
                     "open a pull request that changes the text back.")
        else:
            reply = make_branch(api.repo, number, pr.get("merge_commit_sha", ""), by, cwd)
    api.call("POST", f"/repos/{{repo}}/issues/{number}/comments", {"body": reply})
    return reply


def make_branch(repo, number, sha, by, cwd="."):
    branch = f"undo-{number}"
    if git("ls-remote", "--exit-code", "--heads", "origin", branch, cwd=cwd).returncode == 0:
        return f"@{by}: a branch that undoes this is already there. [Open the pull request]({open_link(repo, number, branch)})."
    if not sha or git("checkout", "-q", "-B", branch, "origin/main", cwd=cwd).returncode:
        return f"@{by}: I couldn't find this change on main, so it can't be undone automatically."
    parents = git("rev-list", "--parents", "-n", "1", sha, cwd=cwd).stdout.split()
    extra = ["-m", "1"] if len(parents) > 2 else []
    done = git("-c", "user.name=github-actions[bot]",
               "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
               "revert", "--no-edit", *extra, sha, cwd=cwd)
    if done.returncode:
        git("revert", "--abort", cwd=cwd)
        return (f"@{by}: later edits overlap this change, so it can't be undone automatically. Edit the text "
                "back by hand in a pull request, or ask in the manuscript's discussion.")
    if git("push", "-q", "origin", branch, cwd=cwd).returncode:
        return f"@{by}: I couldn't save the undo branch. The next `/revert` will try again."
    return (f"@{by}: the undo is ready. [Open the pull request]({open_link(repo, number, branch)}), "
            "then press **Create pull request**. It goes through the same checks and votes as any edit.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["notify", "revert"])
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--by", default="")
    a = ap.parse_args()
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GH_TOKEN", "")
    if not repo or not token:
        sys.exit("needs GITHUB_REPOSITORY and GH_TOKEN")
    api = gov.Api(repo, token)
    if a.action == "notify":
        notify(api, a.pr)
    elif a.by and not gov.is_bot(a.by):
        revert(api, a.pr, a.by)


if __name__ == "__main__":
    main()
