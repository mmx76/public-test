#!/usr/bin/env python3
"""Turn ideas shared through the GitHub issue form into one-line questions in priorities/.

The website's "share an idea" link opens .github/ISSUE_TEMPLATE/idea.yml, which
labels the issue "idea". Each run reads the open idea issues. Each becomes
priorities/P-NNNN.md, holding the question verbatim on one line with no name,
and its issue is closed with a friendly comment naming the new question. There
is no spam check; only a question that holds an email address, phone number or
attached file (kept out to protect people's privacy and the data guard), or one
already on the list, is set aside, and its issue is closed with the reason.
Without GITHUB_TOKEN this does nothing.
"""
import re

from commons import MAX_QUESTION, PRIORITIES, numbered, question_of
import assign_ids
import issue_forms

MAX_PER_RUN = 25
CONTACT = re.compile(r"[^\s@]+@[^\s@]+\.\w+|\+?\d[\d ().-]{8,}\d")


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def held_reason(q, known):
    """Why the light check holds an answer back, or '' if it passes."""
    if not q:
        return "is empty"
    if CONTACT.search(q):
        return "holds an email address or phone number"
    if norm(q) in known:
        return "already on the list"
    return ""


def clean(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text[:MAX_QUESTION]


def take(ideas):
    """ideas: (issue number, question) pairs. Returns ({number: new file name}, {number: reason held})."""
    known = {norm(question_of(p)) for p in numbered().values()}
    known |= {norm(p.read_text(encoding="utf-8")) for p in PRIORITIES.glob("new-*.md")} if PRIORITIES.is_dir() else set()
    new, held = {}, {}
    PRIORITIES.mkdir(exist_ok=True)
    for number, raw in ideas:
        q = clean(raw)
        reason = held_reason(q, known) or ("holds an attached file" if issue_forms.ATTACHMENT.search(raw or "") else "")
        if reason:
            held[number] = reason
            continue
        if len(new) >= MAX_PER_RUN:
            break  # the rest next run
        known.add(norm(q))
        path = PRIORITIES / f"new-idea-{number}.md"
        path.write_text(q + "\n", encoding="utf-8")
        new[number] = path.name
    renamed = dict(assign_ids.assign())
    return {n: renamed.get(name, name) for n, name in new.items()}, held


def main():
    issues = issue_forms.open_issues("idea")
    if not issues:
        return
    new, held = take([(n, form.get("question", "")) for n, _, form in issues])
    for n, name in new.items():
        issue_forms.close(n, f"Thanks! This is now question {name[:-3]} on the list. Vote for it with a 👍 on its "
                             "own issue, which opens within a few hours.")
        print(f"idea #{n} became {name}")
    for n, reason in held.items():
        issue_forms.close(n, f"Thanks for asking! I couldn't add this one because it {reason}. You're welcome to "
                             "share it again without that, or add it yourself by pull request.")
        print(f"idea #{n} held: {reason}")


if __name__ == "__main__":
    main()
