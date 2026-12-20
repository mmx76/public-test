#!/usr/bin/env python3
"""Record an account's status on a question from a comment on the question's issue.

Commands (first line of the comment; add P-NNNN to use them on another issue):
  /claim or /working   working on it now (shown as stale after 3 days unless renewed)
  /park                stopped for now; the work stays for anyone to pick up
  /done                finished their part
  /status <word>       any of: working, park, done
  /release             take the account off the question
Stored in status/claims.json as {"P-0001": [{"user", "status", "on"}]}.

The claim Action runs this with the comment in environment variables, never on
the command line, so nothing in a comment can run as code:
  COMMENT_BODY   the comment text
  COMMENT_USER   the commenter's GitHub login
  ISSUE_TITLE    the issue title, which starts with [P-NNNN]
Prints the reply to post, and writes it to $GITHUB_OUTPUT as `message`.
"""
import os
import re

from commons import STATUS, load_json, numbered, save_json, today


STATUSES = {"working", "park", "done"}
ALIASES = {"claim": "working", "working": "working", "park": "park", "done": "done"}


def handle(body, user, title, day):
    first = body.strip().splitlines()[0].strip() if body.strip() else ""
    m = re.match(r"^/(claim|working|park|done|release|status)\b\s*(.*)$", first, re.I)
    if not m:
        return None
    action, rest = m.group(1).lower(), m.group(2).split()
    pid = next((w.upper() for w in rest if re.fullmatch(r"P-\d{4}", w, re.I)), None)
    words = [w.lower() for w in rest if not re.fullmatch(r"P-\d{4}", w, re.I)]
    pid = pid or (re.match(r"^\[(P-\d{4})\]", title or "") or [None, None])[1]
    if not pid or pid not in numbered():
        return "I couldn't tell which question this is. Comment on the question's own issue, or add its ID, as in `/park P-0007`."
    if action == "status":
        if not words or words[0] not in STATUSES:
            return f"`/status` takes one of: {', '.join(sorted(STATUSES))}."
        status = words[0]
    else:
        status = ALIASES.get(action)
    claims = load_json(STATUS / "claims.json", {})
    others = [c for c in claims.get(pid, []) if c["user"] != user]
    if status:
        others.append({"user": user, "status": status, "on": day.isoformat()})
        msg = f"Recorded on {pid}: **{user}: {status}**."
        if status == "working":
            msg += (" It shows as stale after 3 days unless you comment `/claim` again. Work goes in "
                    f"`projects/{user}/{pid}-<short-name>/`, and anyone may join.")
    else:
        msg = f"Removed {user} from {pid}."
    if others:
        claims[pid] = sorted(others, key=lambda c: c["user"].lower())
    else:
        claims.pop(pid, None)
    save_json(STATUS / "claims.json", claims)
    return msg


def main():
    msg = handle(os.environ.get("COMMENT_BODY", ""), os.environ.get("COMMENT_USER", ""),
                 os.environ.get("ISSUE_TITLE", ""), today())
    if msg is None:
        return
    print(msg)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"message<<__END__\n{msg}\n__END__\n")


if __name__ == "__main__":
    main()
