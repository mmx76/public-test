#!/usr/bin/env python3
"""Update per-project contribution logs after a pull request is merged."""
import json
import os
import pathlib
import re
import urllib.request

BEGIN = "<!-- BEGIN GENERATED ACTIVITY -->"
END = "<!-- END GENERATED ACTIVITY -->"
TABLE_HEADER = "| Merged | Contributors | PR | Summary |"
TABLE_SEPARATOR = "|---|---|---|---|"
PR_MARKER = re.compile(r"<!-- pr:(\d+) -->")
DEFAULT_DOCUMENT = f"""# Contributions

This log records merged pull-request activity. It does not measure effort,
scientific validity, or authorship.

## Merged pull requests

{BEGIN}
{TABLE_HEADER}
{TABLE_SEPARATOR}
{END}

## Credit discussion

When this work becomes a manuscript in manuscripts/, its question's discussion
is where the people signed on settle contributions and authorship under the
venue's rules. Link it here. The activity log does not decide credit.

- Discussion link: _not started_
"""


def project_for_path(path):
    parts = pathlib.PurePosixPath(path).parts
    if (len(parts) < 4 or parts[0] != "projects"
            or any(part in ("", ".", "..") for part in parts[1:3])
            or pathlib.PurePosixPath(path).name == "CONTRIBUTIONS.md"):
        return None
    return "/".join(parts[:3])


def markdown_cell(value):
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def logins(event, commits):
    found = {}
    author = event.get("pull_request", {}).get("user") or {}
    for login in [author.get("login")] + [
        (commit.get("author") or {}).get("login") for commit in commits
    ]:
        if login and not login.endswith("[bot]"):
            found.setdefault(login.casefold(), login)
    return sorted(found.values(), key=str.casefold)


def activity_row(number, merged_at, contributors, title, repo):
    date = merged_at[:10]
    return (
        f"| {date} | {', '.join(f'`@{markdown_cell(login)}`' for login in contributors)} "
        f"| [#{number}](https://github.com/{repo}/pull/{number}) <!-- pr:{number} --> "
        f"| {markdown_cell(title)} |"
    )


def replace_activity(document, row):
    if document.count(BEGIN) != 1 or document.count(END) != 1:
        raise ValueError("CONTRIBUTIONS.md must contain exactly one generated-activity marker pair")
    start = document.index(BEGIN) + len(BEGIN)
    end = document.index(END)
    if start > end:
        raise ValueError("CONTRIBUTIONS.md generated-activity markers are out of order")

    body = document[start:end]
    row_marker = PR_MARKER.search(row)
    if not row_marker:
        raise ValueError("generated activity row is missing its pull request marker")
    number = row_marker.group(1)

    rows = {}
    for line in body.splitlines():
        marker = PR_MARKER.search(line)
        if marker:
            rows[marker.group(1)] = line
        elif line.strip() and line.strip() not in (TABLE_HEADER, TABLE_SEPARATOR):
            raise ValueError("unexpected content inside the generated activity section")
    rows.setdefault(number, row)

    ordered = sorted(
        rows.items(),
        key=lambda item: (item[1].split("|", 2)[1].strip(), int(item[0])),
        reverse=True,
    )
    updated_body = "\n" + "\n".join(
        [TABLE_HEADER, TABLE_SEPARATOR] + [line for _, line in ordered]
    ) + "\n"
    return document[:start] + updated_body + document[end:]


def safe_project_dir(root, project):
    projects_dir = root / "projects"
    if projects_dir.is_symlink():
        raise ValueError("projects/ must not be a symbolic link")
    if not projects_dir.is_dir():
        return None

    current = projects_dir
    for part in pathlib.PurePosixPath(project).parts[1:]:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"{project} contains a symbolic-link directory")
        if not current.exists():
            return None
        if not current.is_dir():
            raise ValueError(f"{project} contains a non-directory path component")
    return current


def update_logs(root, event, files, commits, repo):
    pull_request = event.get("pull_request") or {}
    if not pull_request.get("merged"):
        return []

    number = event.get("number")
    if not isinstance(number, int) or number < 1:
        raise ValueError("merged pull request event is missing a valid number")
    merged_at = pull_request.get("merged_at")
    if not isinstance(merged_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T.*", merged_at):
        raise ValueError("merged pull request event is missing a valid merge time")

    projects = set()
    for item in files:
        for path in (item.get("filename"), item.get("previous_filename")):
            if path:
                project = project_for_path(path)
                if project:
                    projects.add(project)

    contributors = logins(event, commits)
    row = activity_row(number, merged_at, contributors, pull_request.get("title", ""), repo)
    updated = []
    for project in sorted(projects):
        directory = safe_project_dir(root, project)
        if directory is None:
            continue
        log_path = directory / "CONTRIBUTIONS.md"
        if log_path.is_symlink():
            raise ValueError(f"{project}/CONTRIBUTIONS.md must not be a symbolic link")
        old = log_path.read_text(encoding="utf-8") if log_path.exists() else DEFAULT_DOCUMENT
        new = replace_activity(old, row)
        if new != old:
            log_path.write_text(new, encoding="utf-8")
            updated.append(log_path)
    return updated


def api_get(token, repo, endpoint):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/{endpoint}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def api_list(token, repo, endpoint):
    result = []
    page = 1
    while True:
        url = f"https://api.github.com/repos/{repo}/{endpoint}?per_page=100&page={page}"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            entries = json.load(response)
        if not isinstance(entries, list):
            raise ValueError(f"GitHub API returned a non-list response for {endpoint}")
        result.extend(entries)
        if len(entries) < 100:
            return result
        page += 1


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("GITHUB_REPOSITORY is not in owner/repository form")
    token = os.environ["GITHUB_TOKEN"]
    dispatched = os.environ.get("PR_NUMBER", "").strip()
    if dispatched:  # run by hand or by the auto-merge workflow, whose merges start no other workflow
        if not dispatched.isdigit():
            raise ValueError("PR_NUMBER must be a pull request number")
        event = {"number": int(dispatched), "pull_request": api_get(token, repo, f"pulls/{dispatched}")}
    else:
        event_path = pathlib.Path(os.environ["GITHUB_EVENT_PATH"])
        event = json.loads(event_path.read_text(encoding="utf-8"))
    pull_request = event.get("pull_request") or {}
    if not pull_request.get("merged"):
        return
    number = event.get("number")
    if not isinstance(number, int) or number < 1:
        raise ValueError("merged pull request event is missing a valid number")

    files = api_list(token, repo, f"pulls/{number}/files")
    commits = api_list(token, repo, f"pulls/{number}/commits")
    updated = update_logs(pathlib.Path.cwd(), event, files, commits, repo)
    for path in updated:
        print(f"Updated {path.relative_to(pathlib.Path.cwd())}")


if __name__ == "__main__":
    main()
