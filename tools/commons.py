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
BOT_FILES = ("PRIORITIES.md", "docs/priorities.json", "docs/manuscripts/", "status/")
PRIORITIES_START = "<!-- PRIORITIES LIST START -->"
PRIORITIES_END = "<!-- PRIORITIES LIST END -->"


# Paths a person must look at before they merge: anything in data/, data files and tables anywhere.
# .github/workflows/automerge.yml uses this same pattern (a test keeps the two equal).
DATA_REVIEW_PATTERN = (r"(^|/)data/|\.(csv|tsv|nii|mgz|mgh|dcm|ima|gii|cifti|h5|hdf5|parquet|feather|arrow|sav|dta|"
                       r"sas7bdat|rds|rda|rdata|mat|npy|npz|pkl|pickle|xlsx|xls|edf|bdf|set|fif|zip|tar|gz|tgz|"
                       r"7z|bz2|xz|db|sqlite|sqlite3)$")
DATA_REVIEW = re.compile(DATA_REVIEW_PATTERN, re.I)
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


# Commit trailers that mark a commit as made with an AI tool (provenance; used to keep manuscripts' human/ folders human).
AI_TRAILER = re.compile(
    r"^(co-authored-by:.*\b(claude|anthropic|copilot|openai|chatgpt|gpt|codex|gemini|cursor|devin|aider|"
    r"sweep|codegen)\b|.*generated with \[?(claude|codex|copilot|cursor|aider))",
    re.I | re.M)

DATASETS = ROOT / "datasets"
ACCESS = ("public", "derivatives-allowed", "restricted")


def dataset_header(text):
    """{key: value} from a datasets/<name>.md header, or {} if it has none."""
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip():
            out[k.strip()] = v.strip()
    return out


def datasets(root=None):
    """{slug: header} for every datasets/<slug>.md."""
    folder = pathlib.Path(root or ROOT) / "datasets"
    out = {}
    if folder.is_dir():
        for p in sorted(folder.glob("*.md")):
            if p.name.lower() != "readme.md":
                out[p.stem] = dataset_header(p.read_text(encoding="utf-8", errors="replace"))
    return out


def restricted_names(sets):
    """Names and aliases of restricted datasets, longest first."""
    names = set()
    for h in sets.values():
        if h.get("access") == "restricted":
            names |= {a.strip() for a in h.get("aliases", "").split(",") if len(a.strip()) >= 3}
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
