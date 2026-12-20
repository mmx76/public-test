#!/usr/bin/env python3
"""Pull request checks: folders, one-line questions, pre-registration lock, data and secrets.

Everyone works in projects/<their-github-name>/; questions in priorities/ are
append-only, one question per pull request; a pre-registration, where a project
has one, is merged before the work it plans and never changes after.

Usage: python3 tools/check_pr.py --base origin/main
Reads from the environment (the checks Action sets these from the pull request):
  PR_AUTHOR       GitHub login of the pull request's author
  PR_BODY         the pull request's description (a manuscript change may say
                  "Written by: AI", "Written by: human" or "Written by: mixed")
  PR_LABELS       comma-separated labels; a passed contributor vote adds infra:
                    infra        lets a pull request change files outside projects/<author>/
                                 (shared tooling), maintain questions (fix or remove spam) and
                                 withdraw (delete, never edit) a locked pre-registration
Exits 1 with one ::error line per problem.
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

from commons import (ACCESS, AI_TOOLS, AI_TRAILER, BOT_FILES, DATASET_NOTE, MANUSCRIPTS_END, MANUSCRIPTS_START, ROOT, datasets,
                     dataset_header, one_line_problem, readme_priorities, readme_section, restricted_names, today)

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


def ai_touched(base, path):
    """True if a commit in this pull request that touches path names an AI tool."""
    return bool(AI_TRAILER.search(git("log", "--format=%B", f"{base}..HEAD", "--", path)))


def on_base(base, path):
    return subprocess.run(["git", "cat-file", "-e", f"{base}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def added_lines(base, path):
    """Lines a pull request adds or changes in a file."""
    out = git("diff", "-U0", f"{base}...HEAD", "--", path)
    return [l[1:] for l in out.splitlines() if l.startswith("+") and not l.startswith("+++")]



APPEND_ONLY = ("reviews", "verifications", "notes", "versions", "status", "archive", "people")


def manuscript_problems(base, ch, labels, author="", body=None):
    """Living manuscripts: manuscript.md is edited by anyone, one sentence per line; reviews, notes, versions,
    status, the archive and sign-ons are only added; people/ holds each account's own sign-on; human/
    folders hold only text people wrote; a pull request that changes the text says who wrote it."""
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
            if st != "D" and len(parts) >= 5 and parts[3] == "human" and "infra" not in labels \
                    and ai_touched(base, path):
                probs.append((path, f"{sub}/human/ holds only text people wrote, and a commit here names an AI "
                                    f"tool; put AI-written text in {sub}/ai/"))
            if st != "A" or "infra" in labels or path != new:
                continue
            if sub == "people" and author and pathlib.PurePosixPath(path).name.lower() != f"{author.lower()}.md":
                probs.append((path, f"sign on with your own file only: people/{author}.md"))
            if sub == "status" and author and not on_base(base, f"manuscripts/{parts[1]}/people/{author}.md"):
                probs.append((path, f"only people signed on (people/<account>.md merged) record submission or "
                                    "publication; sign on first"))
    taken = {"lab", "labs", "team", "group", "mine"} | {a.lower() for a in (author,) if a}
    taken |= {p.name.lower() for p in (ROOT / "projects").iterdir() if p.is_dir()} if (ROOT / "projects").is_dir() else set()
    for name in sorted(new_ms):
        words = set(name.lower().split("-")[2:])
        if words & taken:
            probs.append((f"manuscripts/{name}/", "a manuscript folder names nobody: name it after the work, not a "
                                                  f"person, account or lab ({', '.join(sorted(words & taken))})"))
        readme = (ROOT / "manuscripts" / name / "README.md")
        text = readme.read_text(encoding="utf-8", errors="replace") if readme.is_file() else ""
        m = build_manuscript.DISCUSSION.search(text)
        if not m or not build_manuscript.DISCUSSION_URL.match(m.group(1)):
            probs.append((f"manuscripts/{name}/README.md",
                          "a new manuscript starts from its question's GitHub Discussion, where people sign on: "
                          "add 'Discussion: https://github.com/<owner>/<repo>/discussions/<number>'"))
    versions = [new for st, _, new in ch if st == "A" and re.match(r"^manuscripts/[^/]+/versions/", new)]
    if versions and any(not re.match(r"^manuscripts/[^/]+/versions/", p) for st, o, n in ch for p in (o, n)):
        probs.append((versions[0], "a version is released in a pull request of its own, with only its versions/ file"))
    numbered = {pathlib.PurePosixPath(p).stem for p in git("ls-tree", "--name-only", base, "--", "priorities/").split()}
    numbered |= build_manuscript.numbered_questions()
    for f in sorted(folders):
        if f.is_dir():
            probs += [(f.relative_to(ROOT).as_posix(), m) for m in build_manuscript.check(f, numbered)]
    return probs


def base_datasets(base):
    """{slug: header} from each dataset's newest note on the base branch."""
    from commons import dataset_header, latest_notes
    out = {}
    paths = git("ls-tree", "-r", "--name-only", base, "--", "datasets/").split()
    for slug, f in latest_notes(paths).items():
        r = subprocess.run(["git", "show", f"{base}:{f}"], cwd=ROOT, capture_output=True, text=True)
        out[slug] = dataset_header(r.stdout)
    return out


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


def data_problems(path, sets=None):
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

    # 2. Questions: append-only, one line, named new-*.md, one new question per pull request.
    q_paths = [p for p in touched if p.startswith("priorities/")]
    new_questions = [new for st, _, new in ch if st == "A" and new.startswith("priorities/")]
    if len(new_questions) > 1:
        err(new_questions[1], "add only one question per pull request")
    if q_paths and "infra" not in labels:  # infra: a passed contributor vote approves maintenance of questions
        if any(not p.startswith("priorities/") for p in touched):
            err(q_paths[0], "a question goes in a pull request of its own, with no other files")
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

    # 3. Folders: everyone works only in projects/<author>/ (and priorities/, above).
    own = f"projects/{author}/"
    sets = base_datasets(base)  # data rules read the base branch, so a PR can't approve its own data
    base_notes = git("ls-tree", "-r", "--name-only", base, "--", "datasets/").split()
    # datasets/ is append-only: a dated note is added, never edited or deleted, by anyone.
    for st, old, new in ch:
        if not (old.startswith("datasets/") or new.startswith("datasets/")):
            continue
        if new == "datasets/README.md":
            if "infra" not in labels:
                err(new, "datasets/README.md changes only after a contributor vote on the rules")
            continue
        if st != "A":
            err(old, "dataset notes are never edited or deleted; add a new dated note instead "
                     "(datasets/<name>/<YYYY-MM-DD>.md)")
            continue
        m = DATASET_NOTE.match(new)
        if not m:
            err(new, "a dataset note goes in datasets/<name>/<YYYY-MM-DD>.md, with a lower-case name")
            continue
        slug, day = m.groups()
        if day > today().isoformat():
            err(new, "is dated in the future")
        older = [p for p in base_notes if p.startswith(f"datasets/{slug}/")]
        if any(pathlib.PurePosixPath(p).stem >= day for p in older):
            err(new, f"must be dated after the newest note already in datasets/{slug}/")
        if sum(1 for _, _, n in ch if n.startswith(f"datasets/{slug}/")) > 1:
            err(new, "add one note per dataset per pull request")
        head = dataset_header((ROOT / new).read_text(encoding="utf-8", errors="replace")) if (ROOT / new).is_file() else {}
        if head.get("access") not in ACCESS:
            err(new, f"needs a header with access: one of {', '.join(ACCESS)} (see datasets/README.md)")
        if head.get("ai_tools") not in AI_TOOLS:
            err(new, f"needs a header with ai_tools: one of {', '.join(AI_TOOLS)} (see datasets/README.md)")
    if "infra" not in labels:
        for p in touched:
            if p.startswith("datasets/"):
                continue
            if p.startswith("manuscripts/") and len(pathlib.PurePosixPath(p).parts) >= 3:
                continue
            if not (p.startswith(own) or p.startswith("priorities/")):
                err(p, f"is outside {own}; pull requests change only files there, or add a question "
                       "(shared tooling needs a passed contributor vote)")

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
    names = restricted_names({**datasets(), **sets})
    for p in added_or_changed:  # no label or vote overrides these
        for prob in data_problems(p, sets) + restricted_problems(p, names):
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
