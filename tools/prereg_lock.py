#!/usr/bin/env python3
"""Record the hash and date of each merged pre-registration in status/prereg-lock.json.

Runs on main after each merge (the maintain Action). A pre-registration is
projects/<user>/<project>/PREREGISTRATION.md; dated amendments sit beside it as
AMENDMENT-YYYY-MM-DD.md. Once locked, a file's text may never change: this
script fails if a locked file's hash no longer matches, and the pull request
check (check_pr.py) rejects any change to one, and any analysis file in a
project folder whose pre-registration is not locked yet.
"""
import datetime as dt
import hashlib
import os
import subprocess
import sys

from commons import ROOT, STATUS, load_json, save_json

LOCK = STATUS / "prereg-lock.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def locked_files():
    base = ROOT / "projects"
    if not base.is_dir():
        return []
    return sorted(list(base.glob("*/*/PREREGISTRATION.md")) + list(base.glob("*/*/AMENDMENT-*.md")))


def main():
    lock = load_json(LOCK, {})
    commit = os.environ.get("GITHUB_SHA") or subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    bad = []
    for p in locked_files():
        rel = p.relative_to(ROOT).as_posix()
        h = sha256(p)
        if rel in lock:
            if lock[rel]["sha256"] != h:
                bad.append(rel)
        else:
            lock[rel] = {"sha256": h, "locked_at": now, "commit": commit}
            print(f"locked {rel} {h[:12]}")
    for rel in sorted(set(lock) - {p.relative_to(ROOT).as_posix() for p in locked_files()}):
        print(f"::warning::{rel} is locked but no longer in the repository")
    if bad:
        for rel in bad:
            print(f"::error file={rel}::this frozen pre-registration changed after it was locked")
        sys.exit(1)
    save_json(LOCK, lock)


if __name__ == "__main__":
    main()
