#!/usr/bin/env python3
"""Undo a merged pull request when anyone comments /revert on it.

  python3 tools/revert.py --pr N --by L   someone (L) commented /revert on pull request N: if it has merged,
                                          push a branch that undoes it and reply with a link that opens the
                                          undo as a pull request

The undo is a pull request like any other: whoever opens it is its author, and it goes through the same
checks and votes. Runs main's own copy of this file, in the base repository, and never runs a pull
request's code. Needs GITHUB_REPOSITORY and GH_TOKEN.
"""
import argparse
import os
import subprocess
import sys
import urllib.parse

import governance as gov


def git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def open_link(repo, number, branch):
    title = urllib.parse.quote(f"Undo #{number}")
    body = urllib.parse.quote(f"Undoes #{number}.\n\nWritten by: human")
    return f"https://github.com/{repo}/compare/main...{branch}?expand=1&title={title}&body={body}"


def revert(api, number, by, cwd="."):
    """Push a branch that undoes merged pull request `number`; returns the friendly reply it posts."""
    pr = api.get(f"/repos/{{repo}}/pulls/{number}")
    if not pr.get("merged_at") and not pr.get("merged"):
        reply = f"Hi @{by}! `/revert` works once a pull request has merged, and this one hasn't yet."
    else:
        reply = make_branch(api.repo, number, pr.get("merge_commit_sha", ""), by, cwd)
    api.call("POST", f"/repos/{{repo}}/issues/{number}/comments", {"body": reply})
    return reply


def make_branch(repo, number, sha, by, cwd="."):
    branch = f"undo-{number}"
    if git("ls-remote", "--exit-code", "--heads", "origin", branch, cwd=cwd).returncode == 0:
        return (f"Hi @{by}! There's already a branch that undoes this. "
                f"[Open it as a pull request]({open_link(repo, number, branch)}) if nobody has yet.")
    if not sha or git("checkout", "-q", "-B", branch, "origin/main", cwd=cwd).returncode:
        return f"Hi @{by}! I couldn't find this change on main, so I couldn't undo it automatically."
    parents = git("rev-list", "--parents", "-n", "1", sha, cwd=cwd).stdout.split()
    extra = ["-m", "1"] if len(parents) > 2 else []
    done = git("-c", "user.name=github-actions[bot]",
               "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
               "revert", "--no-edit", *extra, sha, cwd=cwd)
    if done.returncode:
        git("revert", "--abort", cwd=cwd)
        return (f"Hi @{by}! Later changes overlap this one, so I couldn't undo it automatically. You can still "
                "change the files back by hand in a pull request.")
    if git("push", "-q", "origin", branch, cwd=cwd).returncode:
        return f"Hi @{by}! I made the undo but couldn't save it. Commenting `/revert` again will try once more."
    return (f"Hi @{by}! The undo is ready: [open it as a pull request]({open_link(repo, number, branch)}) "
            "and press **Create pull request**. It goes through the same checks as any change.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--by", required=True)
    a = ap.parse_args()
    repo, token = os.environ.get("GITHUB_REPOSITORY", ""), os.environ.get("GH_TOKEN", "")
    if not repo or not token:
        sys.exit("needs GITHUB_REPOSITORY and GH_TOKEN")
    if not gov.is_bot(a.by):
        revert(gov.Api(repo, token), a.pr, a.by)


if __name__ == "__main__":
    main()
