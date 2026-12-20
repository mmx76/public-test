#!/usr/bin/env python3
"""Build any past state of a manuscript on request, for anyone.

Comment on any issue:  /build P-0007-scanner-share <commit | tag | YYYY-MM-DD>
The Build request action checks the request, builds that state of
manuscripts/<folder>/manuscript.md into HTML, DOCX and PDF as a download (not
published on the website), and replies with the link. A date means the last
commit on main before the end of that day. Only states of main count, so a
pull request's unmerged text can't be built this way. Each account may ask
three times an hour.

  python3 tools/build_request.py check   reads COMMENT_BODY, COMMENTER, GITHUB_REPOSITORY and GH_TOKEN;
                                          writes folder=, commit= or error= to GITHUB_OUTPUT
  python3 tools/build_request.py build --folder F --commit C --out DIR
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.request

import build_manuscript as bm

COMMAND = re.compile(r"^\s*/build\s+(\S+)\s+(\S+)\s*$", re.M)
PER_HOUR = 3


def git(*args):
    r = subprocess.run(["git", *args], cwd=bm.ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def parse(body):
    m = COMMAND.search(body or "")
    if not m:
        return None, None, "write it as: /build <manuscript folder> <commit, tag or YYYY-MM-DD>"
    folder, ref = m.groups()
    if not bm.NAME.match(folder):
        return None, None, f"{folder[:60]} is not a manuscript folder name (P-NNNN-<name>)"
    return folder, ref, ""


def resolve(folder, ref, main="HEAD"):
    """The commit on main that the request names, or an error."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", ref):
        try:
            day = dt.date.fromisoformat(ref)
        except ValueError:
            return None, f"{ref} is not a date"
        commit = git("rev-list", "-1", f"--before={day.isoformat()}T23:59:59Z", main)
    elif re.fullmatch(r"[0-9a-f]{7,40}", ref) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,60}", ref):
        commit = git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    else:
        return None, f"{ref[:60]} is not a commit, tag or date"
    if not commit:
        return None, f"nothing on main matches {ref[:60]}"
    if subprocess.run(["git", "merge-base", "--is-ancestor", commit, main], cwd=bm.ROOT).returncode != 0:
        return None, "only states of main can be built"
    if subprocess.run(["git", "cat-file", "-e", f"{commit}:manuscripts/{folder}/manuscript.md"],
                      cwd=bm.ROOT, capture_output=True).returncode != 0:
        return None, f"manuscripts/{folder}/manuscript.md did not exist at {commit[:12]}"
    return commit, ""


def recent_requests(repo, token, who, now):
    """How many /build requests an account made in the last hour, across the repository."""
    since = (now - dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/issues/comments?since={since}&per_page=100")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=30) as r:
        comments = json.loads(r.read())
    return sum(1 for c in comments if c["user"]["login"] == who and COMMAND.search(c.get("body") or ""))


def check():
    out = []
    folder, ref, error = parse(os.environ.get("COMMENT_BODY", ""))
    commit = None
    if not error:
        commit, error = resolve(folder, ref)
    if not error and os.environ.get("GH_TOKEN"):
        n = recent_requests(os.environ["GITHUB_REPOSITORY"], os.environ["GH_TOKEN"], os.environ.get("COMMENTER", ""),
                            dt.datetime.now(dt.timezone.utc))
        if n > PER_HOUR:
            error = f"each account may ask for {PER_HOUR} builds an hour; try again later"
    out += [f"error={error}"] if error else [f"folder={folder}", f"commit={commit}"]
    with open(os.environ.get("GITHUB_OUTPUT", "/dev/stdout"), "a", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def build(folder, commit, outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    path = bm.MANUSCRIPTS / folder
    text = git("show", f"{commit}:manuscripts/{folder}/manuscript.md")
    readme = git("show", f"{commit}:manuscripts/{folder}/README.md")
    m = re.search(r"^# (.+)$", readme, re.M)
    title = m.group(1).strip() if m else folder
    when = git("log", "-1", "--format=%cs", commit)
    md = out / "state.md"
    md.write_text(f"> State of {folder} at commit {commit[:12]} ({when}), built on request. "
                  "It is not a released version.\n\n" + text + "\n", encoding="utf-8")
    top = (f'<p>State of <code>{folder}</code> at commit <code>{commit[:12]}</code> ({when}), built on request; '
           "not a released version.</p><hr>")
    bm.render(md, out, f"{folder}-{commit[:12]}", title, top)
    md.unlink()
    print(f"built {folder} at {commit[:12]} into {out}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    b = sub.add_parser("build")
    b.add_argument("--folder", required=True)
    b.add_argument("--commit", required=True)
    b.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "check":
        check()
    else:
        if not bm.NAME.match(a.folder) or not re.fullmatch(r"[0-9a-f]{40}", a.commit):
            sys.exit("bad request")
        build(a.folder, a.commit, a.out)


if __name__ == "__main__":
    main()
