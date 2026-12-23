"""Shared helpers for the Scientific Commons tools (standard library only)."""
import datetime as dt
import json
import os
import pathlib
import re

# SCI_COMMONS_ROOT lets the checks run the base branch's tools against a pull request's files.
ROOT = pathlib.Path(os.environ.get("SCI_COMMONS_ROOT") or pathlib.Path(__file__).resolve().parent.parent).resolve()
PRIORITIES = ROOT / "priorities"
STATUS = ROOT / "status"
PID = re.compile(r"^P-(\d{4})$")
MAX_QUESTION = 300

# Files only the Actions write. Pull requests may not touch them.
BOT_FILES = ("PRIORITIES.md", "docs/priorities.json", "docs/open-votes.json", "docs/manuscripts/", "docs/preregistrations/",
             "status/")
PRIORITIES_START = "<!-- PRIORITIES LIST START -->"
PRIORITIES_END = "<!-- PRIORITIES LIST END -->"


MANUSCRIPTS_START = "<!-- MANUSCRIPTS LIST START -->"
MANUSCRIPTS_END = "<!-- MANUSCRIPTS LIST END -->"


def readme_section(text, start_mark, end_mark):
    """The generated README section between two markers, '' if there is none, or None if the markers are broken."""
    if text.count(start_mark) == 0 and text.count(end_mark) == 0:
        return ""
    if text.count(start_mark) != 1 or text.count(end_mark) != 1:
        return None
    start, end = text.index(start_mark), text.index(end_mark)
    return None if end < start else text[start:end + len(end_mark)]


def readme_priorities(text):
    """Return the generated README priorities list, or None if its markers are invalid."""
    if text.count(PRIORITIES_START) != 1 or text.count(PRIORITIES_END) != 1:
        return None
    start = text.index(PRIORITIES_START)
    end = text.index(PRIORITIES_END)
    if end < start:
        return None
    return text[start:end + len(PRIORITIES_END)]


# Commit trailers that mark a commit as made with an AI tool (provenance).
AI_TRAILER = re.compile(
    r"^(co-authored-by:.*\b(claude|anthropic|copilot|openai|chatgpt|gpt|codex|gemini|cursor|devin|aider|"
    r"sweep|codegen)\b|.*generated with \[?(claude|codex|copilot|cursor|aider))",
    re.I | re.M)

RESTRICTED = "datasets/restricted.txt"
NO_AI = "datasets/no-ai.txt"  # same format; datasets whose terms forbid AI tools
DATASET_LISTS = (RESTRICTED, NO_AI)


def restricted_list(text):
    """Names and short names from datasets/restricted.txt, one dataset per line, comma-separated."""
    names = set()
    for line in (text or "").splitlines():
        line = line.split("#", 1)[0]
        names |= {n.strip() for n in line.split(",") if len(n.strip()) >= 3}
    return names


def restricted_names(text=None):
    """Restricted dataset names, longest first (from the working tree when no text is given)."""
    if text is None:
        p = ROOT / RESTRICTED
        text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    names = restricted_list(text) if isinstance(text, str) else set(text)
    return sorted(names, key=len, reverse=True)


def today():
    return dt.datetime.now(dt.timezone.utc).date()


def question_of(path):
    """The one-line question in a priority file."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return lines[0] if lines else ""


def one_line_problem(text):
    """Why a priority file's text breaks the one-line rule, or "" if it doesn't."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) != 1:
        return f"must be exactly one line of text (found {len(lines)})"
    q = lines[0].strip()
    if q.startswith("---") or q.startswith("#"):
        return "must be the question itself, with no header or heading"
    if len(q) > MAX_QUESTION:
        return f"must be at most {MAX_QUESTION} characters (found {len(q)})"
    return ""


def numbered():
    """{"P-0001": path} for every numbered priority."""
    out = {}
    if PRIORITIES.is_dir():
        for p in sorted(PRIORITIES.glob("P-*.md")):
            if PID.match(p.stem):
                out[p.stem] = p
    return out


def load_json(path, default):
    path = pathlib.Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, data):
    """Write JSON in a stable form; return True if the file changed."""
    path = pathlib.Path(path)
    new = json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == new:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new, encoding="utf-8")
    return True


# Results: projects/<account>/<folder>/RESULTS.md, in any layout. Beside a PREREGISTRATION.md it reports on
# that plan. Anywhere else it may name the plan it ran with a "Pre-registration:" line, as a path or a GitHub
# link (someone running another person's plan); without one it is exploratory results, tied to no plan.
PLAN_LINE = re.compile(r"^[ \t>*_-]*Pre-registration:[*_]*[ \t]*(\S*)", re.M | re.I)
PLAN_PATH = re.compile(r"^projects/[\w.-]+/[\w.-]+$")


def plan_named(text):
    """The plan a RESULTS.md names: (None, "") with no Pre-registration line, ("projects/a/b", "") for a line
    naming one by path or GitHub link, or (None, what was written) when the line names no plan's folder."""
    m = PLAN_LINE.search(text)
    if not m:
        return None, ""
    raw = m.group(1).strip("<>()[]`'\".,;")
    path = re.sub(r"^https://github\.com/[\w.-]+/[\w.-]+/(?:blob|tree)/[^/]+/", "", raw)
    path = re.sub(r"^\./", "", path)
    path = re.sub(r"/(?:PREREGISTRATION\.md)?$", "", path)
    return (path, "") if PLAN_PATH.match(path) else (None, raw or "(nothing)")


def results_plan(rel_path, text):
    """The plan folder a RESULTS.md at rel_path reports on, or None (exploratory, or a line that names nothing)."""
    folder = rel_path.rsplit("/", 1)[0]
    if (ROOT / folder / "PREREGISTRATION.md").is_file():
        return folder
    return plan_named(text)[0]
