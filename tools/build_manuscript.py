#!/usr/bin/env python3
"""Build the living manuscripts, one per question folder, and check their layout.

A manuscript belongs to a question, not to a person. It lives in
manuscripts/P-NNNN-<short-name>/ (several manuscripts may answer one question)
and holds:

  README.md               "# <title>", "Question: P-NNNN"
                          and, optionally, one or more "Discussion: <link>" lines
  manuscript.md           the living text, one sentence per line (or manuscript.qmd, in
                          Quarto: built the same way, its code shown and never run)
  references.bib          the entries it cites as [@key], if it cites anything
  reviews/, verifications/
                          reviews and checks of the numbers, one file each, never edited
  notes/                  anything else (change notes, responses); a note whose header says
                          "responds-to: <review file name>" is shown under that review
  Each file's header says "written-by: human", "ai" or "mixed"; a file without one is
  read as AI-written (files from before this, in reviews/ai/ and reviews/human/, keep
  their folder's kind).
  versions/vN.md          a released version; the site keeps every one
  status/YYYY-MM-DD-preprint.md, YYYY-MM-DD-published.md
                          a record that a released version
                          was posted as a preprint or published
  figures/                images the text shows
  archive/                earlier drafts kept for the record, never edited

A manuscript has no owner and its living draft has no authors: authorship is
settled in its discussion, only when someone shapes a version into something to
submit. A version is released once another contributor says yes.
Anyone edits
manuscript.md by pull request and git records every edit; each pull request that
changes it says whether its text is AI-written, human-written or mixed ("Written
by: AI | human | mixed"), and the merge records it as a "Written-by:" trailer.
Edits merge after the checks (see GOVERNANCE.md and tools/governance.py).

A human review or verification starts with a header naming the person:

  ---
  reviewer: Ada Lovelace <ada@example.org>
  date: 2026-12-19
  version: v2            (or the commit reviewed)
  scope: what was reviewed or which numbers were re-derived
  ---

Each manuscript is listed as Published, Preprint, Human reviewed (a person
reviewed or checked its newest version, or its current text if it has no
version yet; only signed reviews marked "written-by: human" count, never an anonymous,
AI-written or mixed one) or Pending human review, and carries a Preprint or Published badge
for each released version recorded that way.

Usage:
  python3 tools/build_manuscript.py manuscripts/<name>   build into manuscripts/<name>/_build/
  python3 tools/build_manuscript.py --all [--check]       every manuscript; --check validates only
  python3 tools/build_manuscript.py --all --publish docs/manuscripts [--readme README.md]

The website shows each manuscript's living draft (rebuilt on every merge) as its
main page, beside every released version. A version is built once, when it is
released, and then kept as it is: docs/manuscripts/<folder>/vN/ holds its page,
DOCX, PDF and what changed since the version before. Any other past state can be
built on request (a "/build" comment; see tools/build_request.py).

Other files in a manuscript folder (a to-do list, say) are up to the people
working on it. Nothing in a manuscript is executed: pandoc reads Markdown with
raw HTML, raw LaTeX and raw blocks turned off (so a script shows as text, and HTML
comments are dropped), in its sandbox where it can, and DOCX and
PDF take only real images from the manuscript's own figures/ folder, so no other
file is read. Formulas ($...$ and $$...$$) become MathML on the page, which
browsers show with no script, and native equations in the DOCX and PDF.
"""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

# SCI_COMMONS_ROOT lets the checks run the base branch's tools against a pull request's files.
ROOT = pathlib.Path(os.environ.get("SCI_COMMONS_ROOT") or pathlib.Path(__file__).resolve().parent.parent).resolve()
MANUSCRIPTS = ROOT / "manuscripts"
PERSON = re.compile(r"^\s*(?P<name>[^<>]+?)\s*<(?P<email>[^<>@\s]+@[^<>@\s]+\.[^<>@\s]+)>\s*$")
NAME = re.compile(r"^(P-\d{4})-[a-z0-9][a-z0-9-]*$")
SECTION = re.compile(r"^(\d{2})-[a-z0-9][a-z0-9-]*\.md$")
VERSION = re.compile(r"^v(\d+)\.md$")
STATUS_FILE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(preprint|published)\.md$")
ACCOUNT = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})\.md$")
QUESTION = re.compile(r"^Question: (P-\d{4})\s*$", re.M)
DISCUSSION = re.compile(r"^Discussion: (\S+)\s*$", re.M)
DISCUSSION_URL = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/discussions/\d+$")
WRITTEN = re.compile(r"^Written-by: (ai|human|mixed)\s*$", re.M | re.I)
INITIAL = re.compile(r"^Initial text: (AI-written|human-written|mixed)", re.M)
CATEGORIES = ("Published", "Preprint", "Human reviewed", "Pending human review")
TEXT = "manuscript.md"
TEXTS = ("manuscript.md", "manuscript.qmd")  # Markdown or Quarto; a manuscript has one of them
WORD = (".docx", ".doc", ".odt", ".rtf")
CROSSREF = re.compile(r"^(fig|tbl|sec|eq|lst|thm|lem|cor|prp|cnj|def|exm|exr)-")
BIB = "references.bib"
CITE = re.compile(r"(?:^|(?<=[\s\[;-]))@([A-Za-z0-9_][\w:.#$%&\-+?<>~/]*)")
BIB_KEY = re.compile(r"^\s*@(?!comment|string|preamble)\w+\s*\{\s*([^,\s]+)\s*,", re.M | re.I)
READER = "markdown-raw_tex-raw_attribute-raw_html"  # raw HTML and LaTeX show as text, so nothing in a page runs
COMMENT = re.compile(r"<!--.*?-->", re.S)  # notes for editors, dropped before pandoc reads the text
SCRIPT_LINK = re.compile(r'\b(href|src|xlink:href)="\s*(?:javascript|vbscript|data)\s*:[^"]*"', re.I)


def defang(page):
    """A built page with any link to a javascript:, vbscript: or data: address made harmless (a Markdown link
    can carry one even with raw HTML off)."""
    p = pathlib.Path(page)
    text = p.read_text(encoding="utf-8")
    fixed = SCRIPT_LINK.sub(r'\1="#"', text)
    if fixed != text:
        p.write_text(fixed, encoding="utf-8")
SUBS = ("reviews", "verifications", "notes")
KINDS = {"human": "human", "ai": "AI-written", "mixed": "mixed"}
LIST_START = "<!-- MANUSCRIPTS LIST START -->"  # the same markers as commons.MANUSCRIPTS_START and _END
LIST_END = "<!-- MANUSCRIPTS LIST END -->"


def header(text):
    """({key: value} from a leading --- block, the text after it)."""
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip():
            out[k.strip().lower()] = v.strip()
    return out, text[m.end():]


def person(head, key="reviewer"):
    """'Name <email>' or 'Name' from a header ('reviewer: Name <email>', or reviewer and email lines).
    The email is optional."""
    who = head.get(key, "").strip()
    if head.get("email") and "<" not in who:
        who = f"{who} <{head['email']}>"
    if PERSON.match(who):
        return who
    return who if who and re.fullmatch(r"[^<>@\n]{2,120}", who) else ""


def shown(who):
    """A person as the website shows them: 'Ada Lovelace (ada at example.org)', never a bare address or a
    mailto link, so address-harvesting bots miss it. The files keep the address as written."""
    m = PERSON.match(who)
    return f"{m.group('name')} ({m.group('email').replace('@', ' at ')})" if m else who


def name_of(who):
    m = PERSON.match(who)
    return m.group("name") if m else who


def rel(p):
    return p.relative_to(ROOT).as_posix()


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def text_path(folder):
    """The manuscript's text file: manuscript.qmd if there is one, else manuscript.md (which may not exist yet)."""
    q = folder / "manuscript.qmd"
    return q if q.is_file() else folder / TEXT


def text_name_at(folder, at):
    """The text file's name as it stood at a commit, or None if it had none."""
    for name in reversed(TEXTS):
        if subprocess.run(["git", "cat-file", "-e", f"{at}:{rel(folder / name)}"], cwd=ROOT,
                          capture_output=True).returncode == 0:
            return name
    return None


def quarto_md(text):
    """Quarto text as plain Markdown, for pandoc: the YAML header and shortcodes dropped, and each code chunk
    shown as code ({r} chunks become r code blocks and their #| options are left out). Nothing is run."""
    text = re.sub(r"\A---\n.*?\n---[ \t]*\n", "", text, flags=re.S)
    out, fence = [], None
    for line in text.splitlines():
        s = line.lstrip()
        if fence is None:
            m = re.match(r"^(`{3,}|~{3,})\s*\{\.?([A-Za-z0-9_+-]+)[^}]*\}\s*$", s)
            if m:
                fence = m.group(1)
                out.append(fence + m.group(2))
                continue
            if s.startswith(("```", "~~~")):
                fence = s[:3]
            out.append(re.sub(r"\{\{<[^>]*>\}\}", "", line))
        else:
            if s.startswith(fence[:3]) and not s.strip("`~"):
                fence = None
            elif s.startswith("#|"):
                continue
            out.append(line)
    return "\n".join(out) + "\n"


def readme(folder):
    return read(folder / "README.md") if (folder / "README.md").is_file() else ""


def title_of(folder):
    m = re.search(r"^# (.+)$", readme(folder), re.M)
    return m.group(1).strip() if m else folder.name


def versions(folder):
    d = folder / "versions"
    found = [(int(VERSION.match(p.name).group(1)), p) for p in d.glob("*.md") if VERSION.match(p.name)] if d.is_dir() else []
    return sorted(found)


def files(folder, sub):
    """A folder's files, oldest name first (files in older ai/ and human/ subfolders count too)."""
    d = folder / sub
    return sorted(d.rglob("*.md"), key=lambda p: p.name) if d.is_dir() else []


def kind_of(p):
    """human, ai or mixed, from the file's "written-by:" header line. Without one, a file in an older human/ or ai/
    subfolder takes that folder's kind, and any other file is read as AI-written."""
    k = header(read(p))[0].get("written-by", "").strip().lower()
    if k in KINDS:
        return k
    return p.parent.name if p.parent.name in ("human", "ai") else "ai"


def discussions(folder):
    """Every Discussion link in the README (there may be several), else the one the Maintain action opened."""
    links = [u for u in DISCUSSION.findall(readme(folder)) if DISCUSSION_URL.match(u)]
    if links:
        return links
    try:
        url = json.loads((ROOT / "status" / "discussions.json").read_text(encoding="utf-8")).get(folder.name, "")
    except (OSError, ValueError, AttributeError):
        return []
    return [url] if DISCUSSION_URL.match(url or "") else []


def discussion(folder):
    found = discussions(folder)
    return found[0] if found else ""


def check(folder, numbered=None):
    """Layout problems in one manuscript folder."""
    problems = []
    m = NAME.match(folder.name)
    if not m:
        return [f"{rel(folder)}: a manuscript folder is named P-NNNN-<short-name>, after the question it answers"]
    text = readme(folder)
    if not re.search(r"^# .+$", text, re.M):
        problems.append(f"{rel(folder)}: README.md needs a title line '# <title>'")
    q = QUESTION.search(text)
    if not q or q.group(1) != m.group(1):
        problems.append(f"{rel(folder)}: README.md needs the line 'Question: {m.group(1)}'")
    if numbered is not None and m.group(1) not in numbered:
        problems.append(f"{rel(folder)}: {m.group(1)} is not a question in priorities/")
    nums = [n for n, _ in versions(folder)]
    if nums != list(range(1, len(nums) + 1)):
        problems.append(f"{rel(folder)}/versions: versions are v1.md, v2.md, ... with no gaps")
    if (folder / "manuscript.md").is_file() and (folder / "manuscript.qmd").is_file():
        problems.append(f"{rel(folder)}: a manuscript has one text file, manuscript.md or manuscript.qmd, not both")
    for p in sorted(folder.iterdir()) if folder.is_dir() else []:
        if p.is_file() and p.suffix.lower() in WORD:
            problems.append(f"{rel(p)}: manuscript text is manuscript.md or manuscript.qmd")
    d = folder / "status"
    if d.is_dir():
        for p in d.iterdir():
            head = header(read(p))[0] if p.is_file() else {}
            released = {f"v{n}" for n, _ in versions(folder)}
            if not STATUS_FILE.match(p.name):
                problems.append(f"{rel(p)}: status files are named YYYY-MM-DD-preprint.md or YYYY-MM-DD-published.md")
            elif not person(head, "by") or not head.get("venue"):
                problems.append(f"{rel(p)}: a status file starts with 'by: Name' and 'venue: <where>'")
            elif head.get("version", "") not in released:
                problems.append(f"{rel(p)}: only a released version can be a preprint or published; name it as "
                                f"'version: vN' ({', '.join(sorted(released)) or 'no version is released yet'})")
    return problems


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def written(folder):
    """AI-written, human-written or mixed, from the Written-by trailers of merged edits to the text."""
    kinds = [k.lower() for k in WRITTEN.findall(git("log", "--format=%B", "--", *(rel(folder / n) for n in TEXTS)))]
    init = INITIAL.search(readme(folder))
    if init:
        kinds.append({"AI-written": "ai", "human-written": "human"}.get(init.group(1), "mixed"))
    if not kinds:
        return "not declared"
    if set(kinds) == {"ai"}:
        return "AI-written"
    if set(kinds) == {"human"}:
        return "human-written"
    return "mixed"


def status(folder):
    """Where a manuscript stands, for the README list and the website."""
    vs = versions(folder)
    newest = f"v{vs[-1][0]}" if vs else ""
    out = {"category": "Pending human review", "question": folder.name[:6], "versions": [f"v{n}" for n, _ in vs],
           "written": written(folder),
           "discussion": discussion(folder),
           "discussions": discussions(folder),
           "reviewers": [], "date": "", "venue": "", "link": "", "badges": []}
    when = git("log", "--format=%cI", "--", rel(folder)).split()  # newest first; needs the full history
    out.update(started=when[-1] if when else "", updated=when[0] if when else "")
    for sub in ("reviews", "verifications"):
        for p in files(folder, sub):
            head = header(read(p))[0]
            if kind_of(p) != "human":
                continue  # only human work counts toward Human reviewed
            who = person(head)
            if not who or who.lower() == "anonymous":
                continue  # only signed reviews count; anonymous ones are shown but move nothing
            name = name_of(who)
            if name not in out["reviewers"]:
                out["reviewers"].append(name)
            if not newest or head.get("version", "") == newest:
                out["category"] = "Human reviewed"
    d = folder / "status"
    marks = sorted(p for p in d.glob("*.md") if STATUS_FILE.match(p.name)) if d.is_dir() else []
    released = {f"v{n}" for n, _ in vs}
    for p in marks:
        head = header(read(p))[0]
        if head.get("version", "") not in released:
            continue  # only a released version gets a badge
        link = head.get("link", "") if head.get("link", "").startswith("https://") else ""
        kind = "Published" if p.name.endswith("published.md") else "Preprint"
        out["badges"].append({"kind": kind, "version": head["version"], "venue": head.get("venue", ""),
                              "date": p.name[:10], "link": link})
    if out["badges"]:
        best = max(out["badges"], key=lambda b: (b["kind"] == "Published", b["date"]))
        out.update(category=best["kind"], date=best["date"], venue=best["venue"], link=best["link"])
    return out


def cited_keys(text):
    """Citation keys a manuscript cites as [@key] or @key, outside code, the YAML header and Quarto
    cross-references such as @fig-1."""
    keys, fence = set(), False
    text = re.sub(r"\A---\n.*?\n---[ \t]*\n", "", text, flags=re.S)
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence:
            continue
        for k in CITE.findall(re.sub(r"`[^`]*`", "", line)):
            k = k.rstrip(":.#$%&-+?<>~/")
            if not CROSSREF.match(k):
                keys.add(k)
    return keys


def bib_keys(text):
    return set(BIB_KEY.findall(text or ""))


def bib_of(folder, at=None):
    """The manuscript's references.bib, now or at a commit ("" if it has none)."""
    if at is None:
        return read(folder / BIB) if (folder / BIB).is_file() else ""
    return git("show", f"{at}:{rel(folder / BIB)}")


def without_empty_references(text):
    """The text without a References heading (and its empty {#refs} block) left at its end: the build adds its own."""
    return re.sub(r"(?:^|\n)#{1,6}[ \t]+(?:References|Bibliography)[ \t]*(?:\{[^}\n]*\})?[ \t]*#*\s*"
                  r"(?::{3,}[ \t]*\{[ \t]*#refs[ \t]*\}\s*:{3,}\s*)?\Z", "", text, flags=re.I)


def text_of(folder, at=None):
    """The manuscript's text, now or as it stood at a commit."""
    if at is None:
        p = text_path(folder)
        text, name = (read(p), p.name) if p.is_file() else ("", TEXT)
    else:
        name = text_name_at(folder, at) or TEXT
        text = git("show", f"{at}:{rel(folder / name)}")
    return quarto_md(text) if name.endswith(".qmd") else text


FIGURE_TYPES = {".png": (b"\x89PNG\r\n\x1a\n",), ".jpg": (b"\xff\xd8\xff",), ".jpeg": (b"\xff\xd8\xff",),
                ".gif": (b"GIF87a", b"GIF89a"), ".webp": (b"RIFF",)}
PDF_FIGURES = (".png", ".jpg", ".jpeg")  # what LaTeX can place in a PDF
IMAGE = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]*)([^)]*)\)")


def figure_files(folder, at=None):
    """{"figures/<name>": bytes} for the real image files in the manuscript's own figures/ folder, now or at a
    commit: only plain files (never links) of the picture types the checks accept, whose first bytes match."""
    out = {}
    if at is None:
        d = folder / "figures"
        found = [(p.relative_to(folder).as_posix(), p) for p in sorted(d.rglob("*"))] if d.is_dir() else []
        items = [(r, p.read_bytes()) for r, p in found if p.is_file() and not p.is_symlink()
                 and not any(q.is_symlink() for q in p.relative_to(folder).parents if str(q) != ".")]
    else:
        items = []
        for line in git("ls-tree", "-r", at, "--", rel(folder / "figures") + "/").splitlines():
            meta, _, path = line.partition("\t")
            mode, kind, sha = meta.split()
            if kind == "blob" and mode in ("100644", "100755"):
                r = subprocess.run(["git", "cat-file", "blob", sha], cwd=ROOT, capture_output=True)
                items.append((pathlib.PurePosixPath(path).relative_to(rel(folder)).as_posix(), r.stdout))
    for r, data in items:
        magic = FIGURE_TYPES.get(pathlib.PurePosixPath(r).suffix.lower())
        if magic and data.startswith(magic) and (not r.lower().endswith(".webp") or data[8:12] == b"WEBP"):
            out[r] = data
    return out


def stage_figures(figs, dest):
    """Write the figures under dest/figures/, after clearing out any left from an earlier build."""
    d = dest / "figures"
    if d.is_dir():
        shutil.rmtree(d)
    for r, data in figs.items():
        p = dest / r
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def safe(md_text, figures=None):
    """Text pandoc may read for the DOCX and PDF. A leading YAML block is dropped (the title comes from the
    README), and an image stays only when it names one of figures ("figures/<name>") exactly; any other image,
    an outside link included, becomes "[figure: caption]", so nothing outside the manuscript's figures is read.
    With figures None the text is returned as it is (the web page only links its images)."""
    if figures is None:
        return md_text
    md_text = re.sub(r"\A---\n.*?\n---[ \t]*\n", "", md_text, flags=re.S)
    allowed = set(figures)

    def keep(m):
        path = m.group(2).strip("<>")
        return m.group(0) if path in allowed else f"[figure: {m.group(1)}]"
    return IMAGE.sub(keep, md_text)


def version_commit(path):
    """The commit that released a version: the one that added its file."""
    found = git("log", "--diff-filter=A", "--format=%H", "--", rel(path)).split()
    return found[-1] if found else None


PAGE_CSS = """<style>
  :root { color-scheme: light dark; --muted: #6b7280; --line: #d1d5db; --accent: #2563eb; --soft: rgba(37,99,235,.07); }
  html { color: CanvasText; background: Canvas; }
  body { font: 17px/1.65 system-ui, -apple-system, "Segoe UI", sans-serif; max-width: 42rem; margin: 2rem auto;
         padding: 0 1.1rem 4rem; hyphens: auto; overflow-wrap: break-word; }
  header#title-block-header h1.title { font-size: 1.9rem; line-height: 1.25; margin: .6rem 0 1rem; }
  h1, h2, h3, h4 { line-height: 1.3; }
  h1 { font-size: 1.55rem; margin-top: 2.6rem; }
  h2 { font-size: 1.3rem; margin-top: 2.4rem; padding-bottom: .2rem; border-bottom: 1px solid var(--line); }
  h3 { font-size: 1.08rem; margin-top: 1.8rem; }
  a { color: var(--accent); }
  a:visited { color: var(--accent); }
  blockquote { margin: 1.2rem 0; padding: .6rem 1rem; border-left: 3px solid var(--accent); background: var(--soft); color: inherit; }
  table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: .95rem; display: block; overflow-x: auto; }
  th, td { text-align: left; padding: .45rem .5rem; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { font-weight: 600; color: var(--muted); }
  img { max-width: 100%; height: auto; }
  figure { margin: 1.5rem 0; } figcaption { color: var(--muted); font-size: .92rem; margin-top: .4rem; }
  code { font-size: .9em; } pre { overflow-x: auto; padding: .8rem; border: 1px solid var(--line); border-radius: .4rem; }
  .csl-entry { margin: .5rem 0; padding-left: 1.5em; text-indent: -1.5em; }
  nav.ms { border: 1px solid var(--line); border-radius: .6rem; padding: .9rem 1rem; margin: 0 0 2rem; font-size: .95rem; line-height: 1.5; }
  nav.ms p { margin: .45rem 0; }
  nav.ms .crumb { color: var(--muted); font-size: .9rem; margin-top: 0; }
  nav.ms .tags span { display: inline-block; margin: 0 .35rem .3rem 0; padding: .1rem .55rem; border-radius: 1rem;
                      background: var(--soft); font-size: .88rem; }
  nav.ms .actions a { display: inline-block; margin: .2rem .35rem .2rem 0; padding: .5rem .8rem; min-height: 2.6rem;
                      box-sizing: border-box; border: 1px solid var(--accent); border-radius: .5rem; text-decoration: none; }
  nav.ms .actions a:hover, nav.ms .actions a:focus { background: var(--accent); color: #fff; }
  nav.ms .tags a.badge { display: inline-block; margin: 0 .35rem .3rem 0; padding: .1rem .55rem; border-radius: 1rem;
                        border: 1px solid var(--accent); font-size: .88rem; text-decoration: none; }
  nav.ms .how { border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); margin: .6rem 0; padding: .4rem 0; }
  nav.ms .how-title { font-weight: 600; margin: .3rem 0; }
  nav.ms .step { display: flex; flex-wrap: wrap; align-items: center; gap: .2rem .7rem; margin: .45rem 0; }
  nav.ms .step a { display: inline-block; padding: .5rem .8rem; min-height: 2.6rem; box-sizing: border-box;
                   border: 1px solid var(--accent); border-radius: .5rem; text-decoration: none; white-space: nowrap; }
  nav.ms .step a:hover, nav.ms .step a:focus { background: var(--accent); color: #fff; }
  nav.ms .step span { flex: 1 1 16rem; font-size: .9rem; }
  nav.ms .meta, nav.ms details { color: var(--muted); font-size: .9rem; }
  nav.ms details p { color: CanvasText; }
  nav.ms summary { cursor: pointer; }
  @media (max-width: 600px) { body { font-size: 16px; margin-top: 1rem; } header#title-block-header h1.title { font-size: 1.55rem; } }
  @media print { nav.ms { display: none; } body { max-width: none; font-size: 11pt; } }
</style>
"""


def render(md, out, stem, title, top_html, html_name=None, bib="", doc_md=None, figures=()):
    """HTML, DOCX and PDF from a Markdown file, if pandoc is installed; bib is references.bib's text. doc_md, if
    given, is the Markdown for the DOCX and PDF when it differs from the page's."""
    if not shutil.which("pandoc"):
        return
    out, md = pathlib.Path(out).resolve(), pathlib.Path(md).resolve()  # pandoc runs from out/ for the figures
    doc_md = pathlib.Path(doc_md).resolve() if doc_md else None
    refs = out / f"{stem}-references.bib"
    cite = []
    if bib.strip():
        refs.write_text(bib, encoding="utf-8")
        cite = ["--citeproc", "--bibliography", str(refs)]
    top = out / f"{stem}-links.html"
    top.write_text(top_html, encoding="utf-8")
    head = out / f"{stem}-style.html"
    head.write_text(PAGE_CSS, encoding="utf-8")
    # HTML comments are notes for editors: drop them, since with raw HTML off they would show as text.
    page = out / f"{stem}-page.md"
    page.write_text(COMMENT.sub("", md.read_text(encoding="utf-8")), encoding="utf-8")
    # The DOCX and PDF embed only the manuscript's own figures, staged in out/figures/ and read from out/.
    source = COMMENT.sub("", (doc_md or md).read_text(encoding="utf-8"))
    bare = out / f"{stem}-doc.md"
    bare.write_text(safe(source, figures), encoding="utf-8")
    bare_pdf = out / f"{stem}-pdf.md"
    bare_pdf.write_text(safe(source, [f for f in figures if f.lower().endswith(PDF_FIGURES)]), encoding="utf-8")
    meta = ["--metadata", f"title={title}", "-f", READER, *cite]
    subprocess.run(["pandoc", "--sandbox", str(page), "--standalone", "--mathml", *meta, "--include-before-body",
                    str(top), "--include-in-header", str(head), "-o", str(out / (html_name or f"{stem}.html"))], check=True)
    defang(out / (html_name or f"{stem}.html"))
    where = ["--resource-path", str(out)]
    subprocess.run(["pandoc", str(bare), *meta, *where, "-o", str(out / f"{stem}.docx")], check=True, cwd=out)
    engine = next((e for e in ("xelatex", "pdflatex") if shutil.which(e)), None)
    if engine:
        res = subprocess.run(["pandoc", str(bare_pdf), *meta, *where, f"--pdf-engine={engine}", "-V",
                              "geometry:margin=1in", "-o", str(out / f"{stem}.pdf")], capture_output=True, text=True, cwd=out)
        if res.returncode:
            print(f"::warning::{stem}: PDF not built: {res.stderr.strip()[-300:]}")
    top.unlink()
    head.unlink()
    bare.unlink()
    page.unlink()
    bare_pdf.unlink()
    if cite:
        refs.unlink()


def build(folder):
    """The living draft. Its page opens with the reviews and verifications and the people who signed them, then
    the text; the DOCX and PDF hold the text first, then the reviews, so they read as a manuscript."""
    title = title_of(folder)
    st = status(folder)
    bib = bib_of(folder)
    text = [f"> Living draft ({st['written']}), rebuilt on every merge. Anyone can edit it by pull request; "
            "every edit is in the git history.", "",
            (without_empty_references(text_of(folder)) if bib.strip() else text_of(folder)).strip() or "No text yet.", ""]
    if bib.strip():
        text += ["## References", "", "::: {#refs}", ":::", ""]
    text += [f"[Recent changes to this text]({history_url(folder)}): every edit, who made it and when.", ""]
    credits, reviews = [], ["## Reviews and verifications", ""]
    answers = {}  # review file stem -> [note]: notes whose header says "responds-to: <review>"
    for p in files(folder, "notes"):
        target = header(read(p))[0].get("responds-to", "").strip()
        if target:
            answers.setdefault(pathlib.PurePosixPath(target).stem, []).append(p)
    entries = [(f"{KINDS[kind_of(p)]} review", p) for p in files(folder, "reviews")]
    entries += [(f"{KINDS[kind_of(p)]} verification", p) for p in files(folder, "verifications")]
    if not entries:
        reviews += ["None yet.", ""]
    for kind, p in entries:
        head, body = header(read(p))
        who = person(head) or head.get("reviewer", "")
        if who.lower() == "anonymous":
            who = ""
        if kind.startswith("human") and who:
            credits.append((shown(who), kind, head.get("date", ""), head.get("scope", "")))
        by = shown(who) if who else ("anonymous" if kind.startswith("human") else "")
        full = f"https://github.com/{repo_name()}/blob/main/{rel(p)}"
        files_line = re.findall(r"\[Attached (?:DOCX|PDF)\]\([^)\n]+\)", attachment_links(p, body))
        reviews += [f"### {p.stem} ({kind}{', ' + by if by else ''})", "",
                    preview(re.sub(r"\[Attached (?:DOCX|PDF)\]\([^)\n]*\)", "", body)) or "(see the attached file)", "",
                    " · ".join([f"[Read the full review]({full})"] + files_line
                               + [f"[Respond]({respond_link(folder, p)})"]), ""]
        for note in answers.get(p.stem, []):
            reviews += [f"#### Response ({KINDS[kind_of(note)]})", "",
                        preview(header(read(note))[1]), "",
                        f"[Read the full response](https://github.com/{repo_name()}/blob/main/{rel(note)})", ""]
    signed = ["## Signed human reviews and checks", "",
              "Reviews are suggestions: nobody has to act on them, and they never block a change. A name is optional; "
              "each person below signed a review or a check of the numbers with theirs.", ""]
    if credits:
        signed += ["| Person | Contribution | Date | Scope |", "|---|---|---|---|"]
        signed += [f"| {w} | {k} | {d} | {s} |" for w, k, d, s in credits] + [""]
    else:
        signed += ["None yet.", ""]
    out = folder / "_build"
    out.mkdir(exist_ok=True)
    figs = figure_files(folder)
    stage_figures(figs, out)
    md = out / "living.md"
    md.write_text("\n".join(signed + reviews + text) + "\n", encoding="utf-8")
    doc = out / "living-doc.md"
    doc.write_text("\n".join(text + reviews + signed) + "\n", encoding="utf-8")
    render(md, out, "manuscript", title, links_html(folder, st), html_name="index.html", bib=bib, doc_md=doc,
           figures=sorted(figs))
    print(f"built {rel(md)}")


def build_version(folder, n, path, outdir):
    """A released version, built once into outdir/vN/ and never rebuilt: its page, DOCX, PDF and changes."""
    at = version_commit(path)
    if not at:
        return False
    vdir = outdir / f"v{n}"
    vdir.mkdir(parents=True, exist_ok=True)
    title, st = title_of(folder), status(folder)
    when = git("log", "-1", "--format=%cs", at).strip()
    note = header(read(path))[1].strip()
    text = text_of(folder, at)
    md = vdir / f"v{n}.md"
    bib = bib_of(folder, at)
    refs = "\n\n## References\n\n::: {#refs}\n:::\n" if bib.strip() else ""
    shown_text = (without_empty_references(text) if bib.strip() else text).strip() or "No text."
    md.write_text(f"> Version {n}, released {when} and frozen. {note}\n\n{shown_text}\n{refs}", encoding="utf-8")
    figs = figure_files(folder, at)  # the figures as they were when this version was released
    stage_figures(figs, vdir)
    render(md, vdir, f"v{n}", f"{title} (version {n})", links_html(folder, st, version=n), html_name="index.html",
           bib=bib, figures=sorted(figs))
    md.unlink()
    prev_at = version_commit(folder / "versions" / f"v{n - 1}.md") if n > 1 else None
    old = text_of(folder, prev_at) if prev_at else ""
    (vdir / "changes.html").write_text(changes_html(folder, n, old, text, prev_at, at), encoding="utf-8")
    return True


def changes_html(folder, n, old, new, old_at, new_at):
    """What changed since the version before, line by line (one sentence per line keeps it readable)."""
    import difflib
    a, b = old.splitlines(), new.splitlines()
    rows = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        rows += [f'<p class="del">− {html.escape(x)}</p>' for x in a[i1:i2]]
        rows += [f'<p class="ins">+ {html.escape(x)}</p>' for x in b[j1:j2]]
    repo = repo_name()
    since = f"v{n - 1}" if n > 1 else "nothing (first version)"
    compare = (f'<a href="https://github.com/{repo}/compare/{old_at[:12]}...{new_at[:12]}">compare on GitHub</a> · '
               if old_at else "")
    hist = f"https://github.com/{repo}/commits/main/manuscripts/{folder.name}/{text_path(folder).name}"
    return ("<!DOCTYPE html><meta charset=\"utf-8\"><title>" + html.escape(title_of(folder)) + f" v{n}: what changed</title>"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">" + PAGE_CSS +
            "<style>.del{background:rgba(220,38,38,.12);margin:.15rem 0;padding:.1rem .4rem}"
            ".ins{background:rgba(22,163,74,.12);margin:.15rem 0;padding:.1rem .4rem}</style>"
            f"<h1>{html.escape(title_of(folder))}</h1><p>Version {n} compared with {since}. "
            f'<a href="index.html">version {n}</a> · <a href="../">living draft</a> · {compare}'
            f'<a href="{html.escape(hist)}">every edit</a></p>'
            + ("".join(rows) or "<p>No changes to the text.</p>"))


def site_config():
    try:
        return json.loads((ROOT / "docs" / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def repo_name():
    return os.environ.get("GITHUB_REPOSITORY") or site_config().get("repo") or "sci-commons/sci-commons"


def preview(text, limit=280):
    """A short plain-text preview of a review or response: its first words, without headings, links or markup."""
    text = re.sub(r"!?\[([^\]\n]*)\]\([^)\n]*\)", r"\1", text)          # links and images: keep their words
    text = re.sub(r"^\s{0,3}(#+|>|[-*+]|\d+\.)\s*", "", text, flags=re.M)  # headings, quotes, list marks
    text = re.sub(r"[*_`]+", "", text)
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(".,;:") + "…"


def respond_link(folder, review):
    """GitHub's editor on a new response note, its header already naming the review it answers."""
    import urllib.parse
    body = f"---\nresponds-to: {review.name}\nwritten-by: human\n---\n\n"
    q = urllib.parse.urlencode({"filename": f"{dt.datetime.now(dt.timezone.utc).date().isoformat()}-response-to-{review.stem}.md", "value": body},
                               quote_via=urllib.parse.quote)
    return f"https://github.com/{repo_name()}/new/main/{rel(folder)}/notes?{q}"


def attachment_links(review, text):
    """A review's own files (the DOCX or PDF it came with) linked on GitHub, since the website copies only the
    manuscript's own pages: relative links to them are pointed there, and any not linked yet are listed."""
    # Reviews filed earlier may hold the file's whole text or its comments, copied in: the page shows neither,
    # since copied text and comments read badly. The file itself is linked.
    text = re.sub(r"\n## Text of the attached (DOCX|PDF)[^\n]*\n.*?(?=\n## Comments in the |\Z)", "", text, flags=re.S)
    text = re.sub(r"\n(## Comments in the (DOCX|PDF)|\*\*Comments in the attached (DOCX|PDF):\*\*)\n.*?(?=\n## |\Z)", "",
                  text, flags=re.S)
    text = re.sub(r"!?\[[^\]\n]*\]\(\(attached (DOCX|PDF), copied below\)\)", r"[Attached \1](ATTACHMENT)", text)
    folder = review.parent
    files = sorted(f for f in folder.glob(review.stem + ".*") if f.suffix.lower() in (".docx", ".pdf"))
    if not files:
        return text
    base = f"https://github.com/{repo_name()}/blob/main/{rel(folder)}/"
    for f in files:
        text = text.replace(f"]({f.name})", f"]({base}{f.name})").replace("](ATTACHMENT)", f"]({base}{f.name})", 1)
    missing = [f for f in files if base + f.name not in text]
    if missing:
        links = " · ".join(f"[Attached {f.suffix[1:].upper()}]({base}{f.name})" for f in missing)
        text = text.rstrip() + "\n\n" + links
    return text.replace("](ATTACHMENT)", ")")


def history_url(folder):
    """GitHub's list of every commit that changed the manuscript's text."""
    return f"https://github.com/{repo_name()}/commits/main/manuscripts/{folder.name}/{text_path(folder).name}"


def review_form(name):
    """The address of the GitHub review form for one manuscript, with its name filled in."""
    return f"https://github.com/{repo_name()}/issues/new?template=review.yml&manuscript={name}"


HOW = (("Edit", "Anyone can suggest an edit. It merges once the checks pass, and anyone can undo a merged change "
                "with /revert."),
       ("Release", "Anyone can propose a version; it's released once another contributor says yes."))


def how_box(folder, st):
    """The "How this manuscript works" box: each line beside the button that does it."""
    buttons = change_buttons(folder, st)[:2]
    rows = "".join(f'<div class="step">{b}<span><b>{k}:</b> {html.escape(t)}</span></div>\n'
                   for b, (k, t) in zip(buttons, HOW))
    return f'<div class="how"><p class="how-title">How this manuscript works</p>\n{rows}</div>\n'


def change_buttons(folder, st):
    """Suggest an edit, Propose a version, and Mark preprint or published: each opens a GitHub screen filled in."""
    repo, where = repo_name(), f"manuscripts/{folder.name}"
    import urllib.parse
    q = urllib.parse.quote
    out = [f'<a href="https://github.com/{repo}/edit/main/{where}/{text_path(folder).name}">Suggest an edit</a>']
    n = len(st["versions"]) + 1
    note = f"What v{n} holds, in a sentence or two, and what changed since the version before.\n"
    out.append(f'<a href="https://github.com/{repo}/new/main/{where}/versions?filename=v{n}.md&amp;value={q(note)}">'
               f"Release this draft as v{n}</a>")
    if st["versions"]:
        latest = st["versions"][-1]
        base = f"https://github.com/{repo}/new/main/{where}/status"
        for kind, venue in (("preprint", "the preprint server"), ("published", "the journal")):
            value = f"---\nby: Your Name <you@example.org>\nvenue: {venue}\nversion: {latest}\nlink: \n---\n"
            script = (f"var d=new Date().toISOString().slice(0,10);window.open('{base}?filename='+d+'-{kind}.md"
                      f"&value={q(value)}');return false;")
            out.append(f'<a href="{html.escape(base)}" onclick="{html.escape(script)}">Mark {latest} {kind}</a>')
    return out


def links_html(folder, st, version=None):
    """The panel at the top of each page: what it is, downloads, review and join, versions and history."""
    repo = repo_name()
    up = "../" if version else ""
    home = "../../../" if version else "../../"
    stem = f"v{version}" if version else "manuscript"
    name = folder.name + (f"-v{version}" if version else "")
    hist = f"https://github.com/{repo}/commits/main/manuscripts/{folder.name}/{text_path(folder).name}"
    if version:
        shown = f"Version {version}, frozen when released"
    else:
        shown = "Living draft, rebuilt on every merge"
    tags = [shown, html.escape(st["written"])]
    if not st["badges"]:
        tags.append(st["category"])
    for b in st["badges"]:
        label = html.escape(f"{b['kind']} {b['version']}: {b['venue']}")
        tags.append(f'<a class="badge" href="{html.escape(b["link"])}">{label}</a>' if b["link"] else label)
    actions = [f'<a href="{stem}.docx" download="{name}.docx">DOCX</a>',
               f'<a href="{stem}.pdf">PDF</a>',
               f'<a href="{html.escape(review_form(folder.name))}">Add a review</a>']
    if not version:
        actions += change_buttons(folder, st)[2:]  # Mark preprint or published, once a version is out
    meta = [f'<a href="{html.escape(hist)}">every edit</a>']
    for i, link in enumerate(st.get("discussions") or ([st["discussion"]] if st["discussion"] else [])):
        meta.append(f'<a href="{html.escape(link)}">discussion{" " + str(i + 1) if i else ""}</a>')
    if version:
        meta.append(f'<a href="changes.html">what changed since '
                    f"{'v' + str(version - 1) if version > 1 else 'the start'}</a>")
    vs = [f'<a href="{up}">living draft</a>'] + [f'<a href="{up}{v}/">{v}</a>' for v in st["versions"]]
    about = ("Suggest an edit opens the text in GitHub's editor: keep one sentence per line, press Propose changes, "
             "and fill in the Written by line. Edits merge once the checks pass; a person's very first change to the "
             "repository waits for a yes from another contributor, or 7 days with no objection. Anyone can undo a "
             "merged change by commenting /revert on its pull request. Cite as [@key] with the entry in "
             "references.bib. Nobody owns a manuscript: a version is released once another "
             "contributor says yes. Reviews are suggestions: "
             "nobody has to act on one. A review is filed with your name, GitHub account and email, all public, as "
             "text or a DOCX or PDF with comments. Disagree with a passage? Say so on the discussion board. To build any past state, comment "
             f"<code>/build {folder.name} &lt;commit, tag or date&gt;</code> on any issue.")
    return (f'<nav class="ms">\n<p class="crumb"><a href="{home}">Scientific Commons</a> · Question {st["question"]}</p>\n'
            f'<p class="tags">{"".join(x if x.startswith("<a ") else f"<span>{x}</span>" for x in tags)}</p>\n'
            + ("" if version else how_box(folder, st)) +
            f'<p class="actions">{" ".join(actions)}</p>\n'
            f'<p class="meta">Versions: {" · ".join(vs)} · {" · ".join(meta)}</p>\n'
            f'<details><summary>How editing and reviews work</summary><p>{about}</p></details>\n'
            '</nav>\n')


def readme_list(entries, base):
    lines = [LIST_START, "## Manuscripts", "",
             "Built from [`manuscripts/`](manuscripts/README.md) by the Manuscripts action. Each opens on its living "
             "draft, which links to every frozen version, DOCX and PDF, its discussion and the review form.", ""]
    for cat in CATEGORIES:
        items = [e for e in entries if e["category"] == cat]
        if not items:
            continue
        lines += [f"### {cat}", ""]
        for e in items:
            facts = [e["question"], e["written"],
                     f"{len(e['versions'])} version(s)" if e["versions"] else "no version yet"]
            for b in e["badges"]:
                label = f"{b['kind']} {b['version']}: {b['venue']}"
                facts.append(f"[{label}]({b['link']})" if b["link"] else label)
            if e["discussion"]:
                facts.append(f"[discussion]({e['discussion']})")
            if e["reviewers"]:
                facts.append("reviewed by " + ", ".join(e["reviewers"]))
            lines.append(f"- [{e['title']}]({base}manuscripts/{e['name']}/) ({' · '.join(facts)})")
        lines.append("")
    lines.append(LIST_END)
    return "\n".join(lines)


def publish(folders, outdir, readme_path=None):
    """Copy each living draft for the website, build any version not built yet, and list every manuscript.

    A version folder (outdir/<name>/vN/) that already exists is never touched again."""
    outdir = pathlib.Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    entries = []
    for f in folders:
        d = outdir / f.name
        d.mkdir(exist_ok=True)
        for old in d.iterdir():
            if old.is_file():
                old.unlink()
        if (d / "figures").is_dir():
            shutil.rmtree(d / "figures")  # figures taken out of a manuscript leave the site too
        if (f / "_build" / "figures").is_dir():
            shutil.copytree(f / "_build" / "figures", d / "figures")
        entry = {"name": f.name, "title": title_of(f), **status(f), "files": [], "built": []}
        for src in sorted((f / "_build").glob("*")) if (f / "_build").is_dir() else []:
            if src.suffix in (".html", ".docx", ".pdf"):
                shutil.copy2(src, d / src.name)
                entry["files"].append(src.name)
        for n, path in versions(f):
            if not (d / f"v{n}").is_dir() and build_version(f, n, path, d):
                entry["built"].append(f"v{n}")
        entries.append(entry)
    entries.sort(key=lambda e: (CATEGORIES.index(e["category"]), e["title"].lower()))
    (outdir / "index.json").write_text(json.dumps({"categories": CATEGORIES, "manuscripts": entries}, indent=1) + "\n",
                                       encoding="utf-8")
    if readme_path:
        owner, name = repo_name().split("/")
        base = (site_config().get("site_url") or f"https://{owner}.github.io/{name}/").rstrip("/") + "/"
        path = pathlib.Path(readme_path)
        text = path.read_text(encoding="utf-8")
        block = readme_list(entries, base)
        # Only a README that keeps the list's markers gets the list; the website lists the manuscripts either way.
        if text.count(LIST_START) == 1 and text.count(LIST_END) == 1:
            a, rest = text.split(LIST_START, 1)
            path.write_text(a + block + rest.split(LIST_END, 1)[1], encoding="utf-8")
    return entries


def all_folders():
    return sorted(p for p in MANUSCRIPTS.iterdir() if p.is_dir()) if MANUSCRIPTS.is_dir() else []


def numbered_questions():
    d = ROOT / "priorities"
    return {p.stem for p in d.glob("P-*.md")} if d.is_dir() else set()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--publish", metavar="DIR")
    ap.add_argument("--readme", metavar="README")
    a = ap.parse_args()
    folders = all_folders() if a.all else [ROOT / a.folder] if a.folder else []
    if not folders and not a.all:
        ap.error("give a manuscript folder or --all")
    numbered = numbered_questions()
    problems = [p for f in folders for p in check(f, numbered)]
    for p in problems:
        print(f"::error::{p}")
    if a.check:
        print(f"{len(folders)} manuscript(s), {len(problems)} problem(s)")
        sys.exit(1 if problems else 0)
    if problems:
        sys.exit(1)
    for f in folders:
        build(f)
    if a.publish:
        publish(folders, a.publish, a.readme)


if __name__ == "__main__":
    main()
