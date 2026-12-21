#!/usr/bin/env python3
"""Pull request checks: folders, one-line questions, pre-registration lock, data, no-AI datasets and secrets.

Everyone works in projects/<their-github-name>/; questions in priorities/ are
append-only, one line each; a pre-registration, where a project
has one, is merged before the work it plans and never changes after.

Usage: python3 tools/check_pr.py --base origin/main
Reads from the environment (the checks Action sets these from the pull request):
  PR_AUTHOR       GitHub login of the pull request's author
  PR_BODY         the pull request's description (a manuscript change may say
                  "Written by: AI", "Written by: human" or "Written by: mixed")
  PR_LABELS       comma-separated labels; a passed rules vote adds infra:
                    infra        lets a pull request change the rule files (.github/, tools/, relay/,
                                 README.md, GOVERNANCE.md, AGENTS.md, the licences, datasets/README.md),
                                 maintain questions (fix or remove spam) and withdraw (delete, never
                                 edit) a locked pre-registration
Exits 1 with one ::error line per problem.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

from governance import is_rule_file
from commons import (AI_TRAILER, BOT_FILES, DATASET_LISTS, MANUSCRIPTS_END, MANUSCRIPTS_START, NO_AI, RESTRICTED,
                     ROOT, one_line_problem, readme_priorities, readme_section, restricted_list, restricted_names)

MAX_BYTES = 5_000_000
MAX_ROWS = 500
SAFE_DIRS = {"synthetic", "simulated"}
# Binary files (pictures, documents, programs) are refused, except pictures in these places.
BINARY_EXT = (".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".bmp", ".webp", ".heic", ".pdf", ".doc", ".docx",
              ".odt", ".ods", ".odp", ".ppt", ".pptx", ".key", ".numbers", ".pages", ".exe", ".dll", ".so",
              ".dylib", ".bin", ".jar", ".whl", ".dmg", ".iso", ".mp4", ".mov", ".avi", ".wav", ".mp3")
PICTURES = (".png", ".jpg", ".jpeg", ".gif", ".webp")
DATA_EXT = (".nii", ".nii.gz", ".mgz", ".mgh", ".dcm", ".ima", ".gii", ".cifti", ".dscalar.nii",
            ".h5", ".hdf5", ".parquet", ".feather", ".arrow", ".sav", ".dta", ".sas7bdat", ".rds",
            ".rda", ".rdata", ".mat", ".npy", ".npz", ".pkl", ".pickle", ".xlsx", ".xls", ".edf",
            ".bdf", ".set", ".fif", ".zip", ".tar", ".gz", ".tgz", ".7z", ".bz2", ".xz", ".db",
            ".sqlite", ".sqlite3")
ID_COLUMN = re.compile(r"^(sub|subject|subj|subjid|subject_?id|participant(_?id)?|src_subject_id|ptid|rid|"
                       r"eid|bblid|record_?id|mrn|scan_?id|session_?id|ses_?id|patient(_?id)?|dob|"
                       r"birth_?date|zip(code)?)$", re.I)
SECRET_NAMES = re.compile(r"(^|/)(\.env(\..*)?|.*\.pem|.*\.key|id_(rsa|dsa|ecdsa|ed25519)|credentials\.json|"
                          r"\.netrc|\.pgpass|.*\.p12|.*\.pfx)$", re.I)
SECRET_TEXT = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "an AWS access key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"), "a GitHub token"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"), "a Slack token"),
    (re.compile(r"\bsk-(ant-)?[A-Za-z0-9_-]{20,}\b"), "an API key"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"), "a Google API key"),
    (re.compile(r"^\s*\*C[A-Za-z0-9./+]{8,}\s*$", re.M), "a FreeSurfer license key"),
]


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def changes(base):
    """[(status, old_path, new_path)]: status is A, M, D or R."""
    out = []
    for line in git("diff", "--name-status", "-M", f"{base}...HEAD").splitlines():
        parts = line.split("\t")
        st = parts[0][0]
        if st == "R":
            out.append(("R", parts[1], parts[2]))
        elif st in "AMDTC":
            out.append(("A" if st == "C" else ("M" if st == "T" else st), parts[1], parts[-1]))
    return out


def on_base(base, path):
    return subprocess.run(["git", "cat-file", "-e", f"{base}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def added_lines(base, path):
    """Lines a pull request adds or changes in a file."""
    out = git("diff", "-U0", f"{base}...HEAD", "--", path)
    return [l[1:] for l in out.splitlines() if l.startswith("+") and not l.startswith("+++")]



APPEND_ONLY = ("reviews", "verifications", "notes", "versions", "status", "archive", "people")


def manuscript_problems(base, ch, labels, author="", body=None):
    """Living manuscripts: manuscript.md is edited by anyone, one sentence per line; reviews, notes, versions,
    status and the archive are only added."""
    import build_manuscript
    probs, folders, text_changed, new_ms = [], set(), False, set()
    for st, old, new in ch:
        for path in {old, new}:
            parts = pathlib.PurePosixPath(path).parts
            if len(parts) < 3 or parts[0] != "manuscripts":
                continue
            folders.add(ROOT / parts[0] / parts[1])
            sub = parts[2]
            if sub == "_build":
                probs.append((path, "_build/ is the build output and is never committed"))
                continue
            if sub == "README.md" and st == "A" and path == new:
                new_ms.add(parts[1])
            if sub == "manuscript.md":
                text_changed = True
                if st != "D" and path == new and (ROOT / path).is_file():
                    for line in added_lines(base, path):
                        if build_manuscript.sentences_on_line(line) > 1:
                            probs.append((path, "one sentence per line, so edits stay small and traceable: "
                                                f"split \"{line.strip()[:80]}\""))
                            break
            if sub in APPEND_ONLY and st != "A" and "infra" not in labels:
                probs.append((path, f"{sub}/ only takes new files: add one instead of changing or removing one"))
    for name in sorted(new_ms):
        readme = (ROOT / "manuscripts" / name / "README.md")
        text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
        # Discussion lines are optional (an Action opens one if there's none), and there may be several.
        for link in build_manuscript.DISCUSSION.findall(text):
            if not build_manuscript.DISCUSSION_URL.match(link):
                probs.append((f"manuscripts/{name}/README.md",
                              "a Discussion line is a link to one of this repository's discussions: "
                              "'Discussion: https://github.com/<owner>/<repo>/discussions/<number>', or leave it out "
                              "and one is opened for you"))
        who = build_manuscript.CORRESPONDING.search(text)
        if not who:
            probs.append((f"manuscripts/{name}/README.md",
                          "a new manuscript names its corresponding author, who decides its authors and answers for "
                          f"preprints and publications (not drafts): 'Corresponding author: Your Name <you@example.org> (@{author or 'account'})'"))
        elif author and who.group("account").lower() != author.lower():
            probs.append((f"manuscripts/{name}/README.md",
                          f"the corresponding author is whoever starts the manuscript, so the line ends in (@{author})"))
    versions = [new for st, _, new in ch if st == "A" and re.match(r"^manuscripts/[^/]+/versions/", new)]
    if versions and any(not re.match(r"^manuscripts/[^/]+/versions/", p) for st, o, n in ch for p in (o, n)):
        probs.append((versions[0], "a version is released in a pull request of its own, with only its versions/ file"))
    numbered = {pathlib.PurePosixPath(p).stem for p in git("ls-tree", "--name-only", base, "--", "priorities/").split()}
    numbered |= build_manuscript.numbered_questions()
    for f in sorted(folders):
        if f.is_dir():
            probs += [(f.relative_to(ROOT).as_posix(), m) for m in build_manuscript.check(f, numbered)]
    return probs


def base_lock(base):
    r = subprocess.run(["git", "show", f"{base}:status/prereg-lock.json"], cwd=ROOT,
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else {}


def in_safe_dir(path):
    return bool(SAFE_DIRS & {p.lower() for p in pathlib.PurePosixPath(path).parts[:-1]})


DATE_OR_YEAR = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}:\d{2}\b|\b(?:19|20)\d{2}\b")


def picture_allowed(path):
    """Pictures may go in docs/assets/ and in a manuscript's figures/ folder, nowhere else."""
    parts = pathlib.PurePosixPath(path).parts
    if not path.lower().endswith(PICTURES):
        return False
    return parts[:2] == ("docs", "assets") or (len(parts) >= 4 and parts[0] == "manuscripts" and parts[2] == "figures")


def data_problems(path):
    """Data never goes in this repository: no data files, per-person tables or binaries."""
    full = ROOT / path
    if not full.is_file():
        return []
    probs = []
    size = full.stat().st_size
    low = path.lower()
    if size > MAX_BYTES:
        probs.append(f"is {size / 1e6:.1f} MB; files over {MAX_BYTES // 1_000_000} MB are not accepted")
    if in_safe_dir(path) and not low.endswith(BINARY_EXT):
        return probs  # tables a script generated, in a folder named synthetic/ or simulated/
    if low.endswith(DATA_EXT):
        probs.append("looks like a data file; this repository never holds data. Link to the source in "
                     "datasets/ and keep the data on your own computer (generated data may go in a folder "
                     "named synthetic/ or simulated/)")
    elif low.endswith(BINARY_EXT) or (b"\0" in full.read_bytes()[:8000] and not low.endswith(PICTURES)):
        if not picture_allowed(path):
            probs.append("is a binary file (a picture, document, recording or program); only pictures in "
                         "docs/assets/ or a manuscript's figures/ folder are accepted")
    elif low.endswith((".csv", ".tsv")):
        text = full.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()
        header = re.split(r"[,\t]", lines[0]) if lines else []
        ids = [h.strip().strip('"') for h in header if ID_COLUMN.match(h.strip().strip('"'))]
        if ids:
            probs.append(f"has a participant-level column ({', '.join(ids)}); only summaries may be committed")
        if len(lines) - 1 > MAX_ROWS:
            probs.append(f"has {len(lines) - 1} rows; tables over {MAX_ROWS} rows look like per-person data")
    return probs


CODE = (".py", ".r", ".rmd", ".qmd", ".ipynb", ".jl", ".sh", ".sql", ".do", ".sas", ".sps", ".m", ".js", ".ts")
AI_WRITTEN = re.compile(r"^\s*Written by:\s*(AI|mixed)\b", re.I | re.M)


def ai_written(base, body):
    """True when the pull request says AI or mixed, or a commit in it carries an AI tool's trailer."""
    if AI_WRITTEN.search(body or ""):
        return True
    return bool(AI_TRAILER.search(git("log", "--format=%B", f"{base}..HEAD")))


def no_ai_problems(base, path, names):
    """Code lines an AI-written pull request adds that name a dataset whose terms forbid AI tools."""
    if not names or not path.lower().endswith(CODE) or path.startswith(("datasets/", "tools/tests/")):
        return []
    rx = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, names)) + r")(?![A-Za-z-])")
    for line in added_lines(base, path):
        m = rx.search(line)
        if m:
            return [f"names {m.group(1)}, whose terms forbid using AI tools with the data, in code an AI wrote; "
                    "this dataset's analysis is written by people (see datasets/no-ai.txt)"]
    return []


BLANKS = (("YOUR-GITHUB-NAME", "your GitHub account name"), ("P-XXXX", "the question's number, like P-0005"),
          ("@your-github-account", "@ and your GitHub account name"), ("you@example.org", "your email"),
          ("Your Name <", "your name"))


def blank_problems(path, added):
    """Template blanks left unfilled in a new pre-registration or manuscript (its path, or its README's top lines)."""
    probs = [f"still has {blank} in its path: put {what} there" for blank, what in BLANKS[:2] if blank in path]
    parts = pathlib.PurePosixPath(path).parts
    if added and (path.endswith("/PREREGISTRATION.md") and parts[0] == "projects"
                  or len(parts) == 3 and parts[0] == "manuscripts" and parts[2] == "README.md"):
        full = ROOT / path
        text = full.read_text(encoding="utf-8", errors="replace") if full.is_file() else ""
        probs += [f"still says {blank}: put {what} there" for blank, what in BLANKS if blank in text]
    return probs


def restricted_problems(path, names):
    """Lines that name a restricted dataset and also hold a number (dates and years aside)."""
    if not names or path.startswith(("datasets/", "tools/tests/")):
        return []
    full = ROOT / path
    if not full.is_file() or full.stat().st_size > MAX_BYTES:
        return []
    raw = full.read_bytes()
    if b"\0" in raw[:8000]:
        return []
    rx = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, names)) + r")(?![A-Za-z-])")
    probs = []
    for i, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
        m = rx.search(line)
        if m and re.search(r"\d", DATE_OR_YEAR.sub("", rx.sub("", line))):
            probs.append(f"line {i} names the restricted dataset {m.group(1)} next to a number; numbers computed "
                         "from restricted data never go in this repository (reword it if it's a false alarm)")
            if len(probs) >= 5:
                break
    return probs


def secret_problems(path):
    probs = []
    if SECRET_NAMES.search(path) or ("freesurfer" in path.lower() and "license" in path.lower()):
        probs.append("looks like a key, credential or license file")
    full = ROOT / path
    if full.is_file() and full.stat().st_size <= MAX_BYTES:
        raw = full.read_bytes()
        if b"\0" not in raw[:8000]:
            text = raw.decode("utf-8", errors="replace")
            probs += [f"contains what looks like {what}" for rx, what in SECRET_TEXT if rx.search(text)]
    return probs


def check(base, author, labels, body=None):
    errors, warnings = [], []

    def err(path, msg):
        errors.append((path, msg))

    ch = changes(base)
    touched = sorted({p for _, old, new in ch for p in (old, new)})
    added_or_changed = sorted({new for st, _, new in ch if st != "D"})
    lock = base_lock(base)

    # 1. Files only the Actions write.
    for p in touched:
        if any(p == b or (b.endswith("/") and p.startswith(b)) for b in BOT_FILES):
            err(p, "is written by the GitHub Actions; pull requests may not change it")
    if "README.md" in touched:
        old = git("show", f"{base}:README.md")
        current_path = ROOT / "README.md"
        current = current_path.read_text(encoding="utf-8") if current_path.exists() else ""
        if readme_priorities(old) != readme_priorities(current) and "infra" not in labels:
            err("README.md", "the generated priorities list is written by the GitHub Actions")
        if (readme_section(old, MANUSCRIPTS_START, MANUSCRIPTS_END)
                != readme_section(current, MANUSCRIPTS_START, MANUSCRIPTS_END) and "infra" not in labels):
            err("README.md", "the generated manuscripts list is written by the GitHub Actions")

    # 2. Questions: append-only, one line, named new-*.md.
    q_paths = [p for p in touched if p.startswith("priorities/")]
    if q_paths and "infra" not in labels:  # infra: a passed contributor vote approves maintenance of questions
        for st, old, new in ch:
            if not (old.startswith("priorities/") or new.startswith("priorities/")):
                continue
            name = pathlib.PurePosixPath(new).name
            if st == "A" and not name.startswith("new-"):
                err(new, "name a new question priorities/new-<anything>.md; an Action gives it a number")
            if st in "MDR":
                err(old, "questions are append-only: existing ones are never edited, renamed or deleted")
            if st != "D" and (ROOT / new).is_file():
                prob = one_line_problem((ROOT / new).read_text(encoding="utf-8", errors="replace"))
                if prob:
                    err(new, f"a question {prob}")

    # 3. Datasets: datasets/ holds only README.md and the two name lists (restricted.txt, no-ai.txt).
    #    A name may be added freely; removing one loosens a guard, so it takes a rules vote (infra).
    def at_base(path):
        shown = subprocess.run(["git", "show", f"{base}:{path}"], cwd=ROOT, capture_output=True, text=True)
        return shown.stdout if shown.returncode == 0 else ""

    def now(path):
        return (ROOT / path).read_text(encoding="utf-8", errors="replace") if (ROOT / path).is_file() else ""

    base_lists = {p: at_base(p) for p in DATASET_LISTS}
    for st, old, new in ch:
        if st != "D" and new.startswith("datasets/") and new not in ("datasets/README.md",) + DATASET_LISTS:
            err(new, "datasets/ holds only README.md, restricted.txt and no-ai.txt; the repository never holds "
                     "data or per-dataset notes")
        for lst in DATASET_LISTS:
            if st in "DR" and old == lst:
                err(old, "this dataset list is never removed or renamed")
    for lst in DATASET_LISTS:
        if lst in touched:
            gone = restricted_list(base_lists[lst]) - restricted_list(now(lst))
            if gone and "infra" not in labels:
                err(lst, f"removing {', '.join(sorted(gone))} from {lst} is a rule change, "
                         "which merges after a rules vote (see GOVERNANCE.md)")
    base_list = base_lists[RESTRICTED]
    if "infra" not in labels:
        for p in touched:
            if p.startswith("datasets/"):
                continue
            if is_rule_file(p):
                err(p, "is one of the rules or the machinery that runs them, which change after a rules vote "
                       "(see GOVERNANCE.md); the vote adds the infra label and these checks then pass")

    # 4. Pre-registrations (optional, but binding once used): merged before the work
    #    it plans, then locked. A folder with no PREREGISTRATION.md is exploratory.
    deleted = {old for st, old, _ in ch if st == "D"}
    for p in touched:
        if p in lock and not (p in deleted and "infra" in labels):  # a passed vote may withdraw one, never edit it
            err(p, "is a locked pre-registration; add a dated AMENDMENT-YYYY-MM-DD.md beside it instead")
    roots = {}
    for p in added_or_changed:
        parts = pathlib.PurePosixPath(p).parts
        if parts[0] == "projects" and len(parts) >= 4:
            roots.setdefault("/".join(parts[:3]), []).append(p)
    for root, files in sorted(roots.items()):
        prereg = f"{root}/PREREGISTRATION.md"
        if prereg in lock:
            continue
        if prereg not in files:
            continue  # no pre-registration here, or one locked: nothing to gate
        before = [f for f in git("ls-tree", "-r", "--name-only", base, "--", root + "/").splitlines()
                  if f != prereg]
        if before:
            err(prereg, f"comes after work already in {root}/ ({len(before)} file(s)); a pre-registration "
                        "must come first, so call that work exploratory or start a new folder")
        for p in files:
            rel = p[len(root) + 1:]
            if rel in ("PREREGISTRATION.md", "README.md"):
                continue
            err(p, f"must wait until {prereg} is merged and locked; a pre-registration goes in first, alone")

    # 4b. Manuscripts: append-only, human/ kept human.
    for p, m in manuscript_problems(base, ch, labels, author, body):
        err(p, m)

    # 5. Data, restricted numbers and 6. secrets.
    # Names on main's list and any this pull request adds: a pull request can't drop a name to slip a number in.
    names = restricted_names(restricted_list(base_list) | restricted_list(
        (ROOT / RESTRICTED).read_text(encoding="utf-8", errors="replace") if (ROOT / RESTRICTED).is_file() else ""))
    no_ai = restricted_names(restricted_list(base_lists[NO_AI]) | restricted_list(now(NO_AI)))
    by_ai = ai_written(base, body)
    added = {new for st, _, new in ch if st == "A"}
    for p in added_or_changed:
        for prob in blank_problems(p, p in added):
            err(p, prob)
    for p in added_or_changed:  # no label or vote overrides these
        for prob in data_problems(p) + restricted_problems(p, names):
            err(p, prob)
        if by_ai:
            for prob in no_ai_problems(base, p, no_ai):
                err(p, prob)
        for prob in secret_problems(p):
            err(p, prob)
    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    a = ap.parse_args()
    labels = {x.strip() for x in os.environ.get("PR_LABELS", "").split(",") if x.strip()}
    errors, warnings = check(a.base, os.environ.get("PR_AUTHOR", ""), labels, os.environ.get("PR_BODY"))
    for p, m in warnings:
        print(f"::warning file={p}::{m}")
    for p, m in errors:
        print(f"::error file={p}::{p} {m}")
    print(f"{len(errors)} problem(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
