#!/usr/bin/env python3
"""Open one GitHub Discussion per question and per manuscript, and record the links.

Run by the Maintain action with GITHUB_TOKEN (discussions: write) and
GITHUB_REPOSITORY. Each question (priorities/P-NNNN.md) and each manuscript
(manuscripts/<folder>/) gets one discussion, where people talk and say they'd
like to take part. Nothing is opened twice: a manuscript whose README.md already
links a discussion keeps it, and an existing discussion whose title starts with
the question's number or the manuscript's folder name is reused. The links go in
status/discussions.json, which the website and the manuscript pages read.

Questions go in the "Questions" category and manuscripts in "Manuscripts"; if a
category is missing, "General" is used. Discussions can only be opened through
GitHub's GraphQL API. Without GITHUB_TOKEN, or with Discussions turned off, this
prints a note and changes nothing. Nothing from a pull request is run here: it
reads only files already on main.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

from commons import ROOT, STATUS, load_json, numbered, question_of, save_json

GRAPHQL = "https://api.github.com/graphql"
MAX_NEW = 10  # discussions opened per run, to stay well under GitHub's limits
FILE = STATUS / "discussions.json"
DISCUSSION = re.compile(r"^Discussion: (https://github\.com/[\w.-]+/[\w.-]+/discussions/\d+)\s*$", re.M)
FOLDER = re.compile(r"^P-\d{4}-[a-z0-9][a-z0-9-]*$")


def wanted(root=ROOT):
    """[(key, kind, title, body, linked)] for every question and manuscript, in order."""
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    out = []
    for pid, path in numbered().items():
        q = question_of(path)
        title = f"{pid}: {q}"[:240]
        body = (f"A place to talk about question **{pid}**: {q}\n\n"
                f"Say here what you'd like to do, find others working on it, and share what you find. "
                f"The question is [`priorities/{pid}.md`](https://github.com/{repo}/blob/main/priorities/{pid}.md).")
        out.append((pid, "Questions", title, body, ""))
    base = root / "manuscripts"
    for folder in sorted(base.iterdir()) if base.is_dir() else []:
        readme = folder / "README.md"
        if not (folder.is_dir() and FOLDER.match(folder.name) and readme.is_file()):
            continue
        text = readme.read_text(encoding="utf-8", errors="replace")
        m = DISCUSSION.search(text)
        first = text.splitlines()[0].lstrip("# ").strip() if text.strip() else folder.name
        body = (f"A place to talk about the manuscript **{first}** (`manuscripts/{folder.name}/`): who'd like to "
                "take part, disagreements over wording, and what to change next. Authorship is optional: "
                "the corresponding author decides co-authorship based on contributions, and only people are authors.")
        out.append((folder.name, "Manuscripts", f"{folder.name}: {first}"[:240], body, m.group(1) if m else ""))
    return out


def plan(items, known, existing):
    """Which links are already settled and which discussions to open.

    items: from wanted(); known: {key: url} already recorded; existing: [(title, url)] on GitHub.
    Returns ({key: url} settled, [(key, category, title, body)] to open)."""
    settled, todo = {}, []
    for key, category, title, body, linked in items:
        if linked:
            settled[key] = linked
            continue
        if key in known:
            settled[key] = known[key]
            continue
        match = next((url for t, url in existing if re.match(rf"\[?{re.escape(key)}\]?(?![\w-])", t)), "")
        if match:
            settled[key] = match
        else:
            todo.append((key, category, title, body))
    return settled, todo


def graphql(token, query, variables=None):
    req = urllib.request.Request(GRAPHQL, method="POST",
                                 data=json.dumps({"query": query, "variables": variables or {}}).encode())
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    if data.get("errors"):
        raise RuntimeError("; ".join(e.get("message", "") for e in data["errors"]))
    return data["data"]


def main():
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY", "")
    if not token or "/" not in repo:
        print("no GITHUB_TOKEN or GITHUB_REPOSITORY: discussions left as they are")
        return
    owner, name = repo.split("/", 1)
    try:
        data = graphql(token, """query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) {
            id hasDiscussionsEnabled discussionCategories(first: 25) { nodes { id name } }
            discussions(first: 100, orderBy: {field: CREATED_AT, direction: DESC}) { nodes { title url } } } }""",
                       {"owner": owner, "name": name})["repository"]
    except (urllib.error.URLError, RuntimeError, KeyError, TypeError) as e:
        print(f"::warning::could not read discussions: {e}")
        return
    if not data.get("hasDiscussionsEnabled"):
        print("::warning::Discussions are turned off (Settings > General > Features): none opened")
        return
    categories = {c["name"].lower(): c["id"] for c in data["discussionCategories"]["nodes"]}
    existing = [(d["title"], d["url"]) for d in data["discussions"]["nodes"]]
    known = load_json(FILE, {})
    settled, todo = plan(wanted(), known, existing)
    for key, category, title, body in todo[:MAX_NEW]:
        cat = categories.get(category.lower()) or categories.get("general")
        if not cat:
            print(f"::warning::no '{category}' or 'General' discussion category: {key} has no discussion yet")
            continue
        try:
            made = graphql(token, """mutation($repo: ID!, $cat: ID!, $title: String!, $body: String!) {
                createDiscussion(input: {repositoryId: $repo, categoryId: $cat, title: $title, body: $body}) {
                discussion { url } } }""", {"repo": data["id"], "cat": cat, "title": title, "body": body})
        except (urllib.error.URLError, RuntimeError) as e:
            print(f"::warning::could not open a discussion for {key}: {e}")
            continue
        settled[key] = made["createDiscussion"]["discussion"]["url"]
        print(f"opened a discussion for {key}: {settled[key]}")
    if settled != known:
        save_json(FILE, dict(sorted(settled.items())))


if __name__ == "__main__":
    sys.exit(main())
