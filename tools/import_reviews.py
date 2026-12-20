#!/usr/bin/env python3
"""Turn reviews shared through the GitHub issue form into human reviews in manuscripts/<name>/reviews/human/.

Each manuscript's page links to .github/ISSUE_TEMPLATE/review.yml with the
manuscript filled in; the form labels the issue "review". Each run reads the
open review issues. A review that passes the checks becomes one file with a
header naming the reviewer (name, email and GitHub account), and is listed on
the manuscript's page like any signed human review; its issue is closed with a
comment linking the file. A review may come as one attached DOCX or PDF file
(comments and tracked changes included): the original is kept beside the .md,
and its text and comments are copied into the .md so the checks can read them.
A file over 10 MB, a DOCX with macros, embedded objects or charts, a PDF with
embedded files or scripts, a PDF whose text can't be read, or any other kind
of attachment is refused. So is a review that names a restricted dataset next
to a number, looks like a data table, holds what looks like a secret, names no
known manuscript, gives no name or an invalid email: its issue is closed with the reason. Without GITHUB_TOKEN this does
nothing.
"""
import io
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile
import pathlib
from html import unescape

import build_manuscript
import issue_forms
import check_pr
from commons import ROOT, datasets, restricted_names, today

MAX_PER_RUN = 25
MAX_CHARS = 40000
MAX_LINKS = 10
EMAIL = re.compile(r"^[^<>@\s]+@[^<>@\s]+\.[^<>@\s]+$")


def one_line(text, limit):
    return re.sub(r"\s+", " ", text or "").strip()[:limit]


def looks_like_table(text):
    """Five or more lines that are mostly numbers split by commas, tabs, semicolons or pipes."""
    rows = [ln for ln in text.splitlines()
            if len(re.findall(r"[,\t;|]", ln)) >= 2 and len(re.findall(r"-?\d+(\.\d+)?", ln)) >= 3]
    return len(rows) >= 5


MAX_FILE = 10_000_000
FILE_LINK = re.compile(r"https://github\.com/user-attachments/files/\d+/[^\s)\]]+?\.(docx|pdf)\b", re.I)


def fetch_attachment(url):
    """The bytes of an issue attachment. GitHub may need the token for a private repository's files."""
    req = urllib.request.Request(url, headers={"User-Agent": "sci-commons-maintain"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(MAX_FILE + 1)


def docx_text(raw):
    """(text, comments, problem) from a .docx file's bytes."""
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
        names = z.namelist()
    except zipfile.BadZipFile:
        return "", "", "isn't a readable DOCX file"
    if any(n.lower().endswith("vbaproject.bin") for n in names):
        return "", "", "holds macros"
    if any(n.startswith(("word/embeddings/", "word/charts/")) for n in names):
        return "", "", "holds embedded objects or charts, which can carry data"
    if "word/document.xml" not in names or sum(i.file_size for i in z.infolist()) > 5 * MAX_FILE:
        return "", "", "isn't a readable DOCX file"

    def paragraphs(xml):
        out = []
        for para in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
            words = re.findall(r"<w:(?:t|delText)(?: [^>]*)?>(.*?)</w:(?:t|delText)>", para, re.S)
            if words:
                out.append(unescape("".join(words)))
        return out

    body = paragraphs(z.read("word/document.xml").decode("utf-8", "replace"))
    comments = []
    if "word/comments.xml" in names:
        xml = z.read("word/comments.xml").decode("utf-8", "replace")
        for c in re.findall(r"<w:comment [^>]*>.*?</w:comment>", xml, re.S):
            who = re.search(r'w:author="([^"]*)"', c)
            text = " ".join(paragraphs(c))
            comments.append(f"- {unescape(who.group(1)) + ': ' if who else ''}{text}")
    return "\n\n".join(body), "\n".join(comments), ""


def pdf_text(raw):
    """(text, comments, problem) from a .pdf file's bytes."""
    if not raw.startswith(b"%PDF"):
        return "", "", "isn't a readable PDF file"
    if re.search(rb"/(EmbeddedFile|JavaScript|JS|Launch)\b", raw):
        return "", "", "holds embedded files or scripts"
    if not shutil.which("pdftotext"):
        return "", "", "couldn't be read here (no PDF reader installed)"
    with tempfile.TemporaryDirectory() as d:
        src = pathlib.Path(d) / "review.pdf"
        src.write_bytes(raw)
        res = subprocess.run(["pdftotext", "-layout", str(src), "-"], capture_output=True, timeout=120)
    text = res.stdout.decode("utf-8", "replace").strip()
    notes = [unescape(m.decode("latin-1")) for m in re.findall(rb"/Contents\s*\(((?:[^()\\]|\\.){1,2000})\)", raw)]
    if res.returncode or not text:
        return "", "", "has no text that can be read (a scanned PDF?)"
    return text, "\n".join(f"- {n}" for n in notes), ""


def take(reviews, day=None):
    """reviews: (issue number, GitHub login, form fields). Returns ({number: file written}, {number: reason held})."""
    names = restricted_names(datasets())
    day = day or today().isoformat()
    written, held = {}, {}
    for number, login, form in reviews:
        get = lambda k: form.get(k) or ""
        if len(written) >= MAX_PER_RUN:
            break  # the rest next run
        name, email = one_line(get("name"), 120), one_line(get("email"), 254)
        slug = one_line(get("manuscript"), 100).strip("/").split("/")[-1]
        folder = ROOT / "manuscripts" / slug
        text = get("review").replace("\r\n", "\n").strip()
        files = list(FILE_LINK.finditer(text))
        others = issue_forms.ATTACHMENT.findall(text)
        reason = ""
        raw, kind, extracted, comments = b"", "", "", ""
        if len(files) > 1 or len(others) > len(files):
            reason = "holds more than one file, or a file other than DOCX or PDF"
        elif files:
            kind = files[0].group(1).lower()
            try:
                raw = fetch_attachment(files[0].group(0))
            except Exception:
                reason = "has a file that couldn't be downloaded"
            if not reason and len(raw) > MAX_FILE:
                reason = "has a file over 10 MB"
            if not reason:
                extracted, comments, problem = (docx_text if kind == "docx" else pdf_text)(raw)
                if problem:
                    reason = f"has a {kind.upper()} file that {problem}"
            note = f"(attached {kind.upper()}, copied below)"
            # GitHub writes an attachment as [name](link): replace the whole link, not just the address
            text = re.sub(r"!?\[[^\]\n]*\]\(\s*" + FILE_LINK.pattern + r"\s*\)", note, text, flags=re.I)
            text = FILE_LINK.sub(note, text)
        if not re.fullmatch(r"[\w.-]+", slug) or not (folder / "README.md").is_file():
            reason = "names no known manuscript"
        elif not name or "<" in name or ">" in name or not EMAIL.match(email or ""):
            reason = "needs a name and a valid email"
        elif not text and not extracted:
            reason = "has no review text"
        elif len(text) > MAX_CHARS:
            reason = f"is longer than {MAX_CHARS} characters"
        elif len(re.findall(r"https?://", text)) > MAX_LINKS:
            reason = f"has more than {MAX_LINKS} links"
        elif looks_like_table(text) or looks_like_table(extracted):
            reason = "looks like a data table; reviews are text, and data never comes in this way"
        if reason:
            held[number] = reason
            continue
        known = [f"v{n}" for n, _ in build_manuscript.versions(folder)]
        asked = one_line(get("version") or get("draft"), 10).lower()
        asked = asked if asked.startswith("v") else f"v{asked}" if asked.isdigit() else ""
        version = asked if asked in known else (known[-1] if known else "current text")
        scope = one_line(get("scope"), 300) or "the whole manuscript"
        account = f"github: @{login}\n" if re.fullmatch(r"[A-Za-z0-9-]{1,39}", login or "") else ""
        path = folder / "reviews" / "human" / f"{day}-review-{number}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        original = path.with_suffix(f".{kind}") if kind else None
        body = text
        if kind:
            body += (f"\n\n## Text of the attached {kind.upper()} ([original]({original.name}))\n\n{extracted}")
            if comments:
                body += f"\n\n## Comments in the {kind.upper()}\n\n{comments}"
        path.write_text(
            f"---\nreviewer: {name} <{email}>\n{account}date: {day}\nversion: {version}\n"
            f"scope: {scope}\nsource: review form, issue #{number}; name and email as given\n---\n\n"
            f"{body.strip()}\n", encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        restricted, secret = check_pr.restricted_problems(rel, names), check_pr.secret_problems(rel)
        if not (restricted or secret) and original:
            original.write_bytes(raw)
        if restricted or secret:
            path.unlink()
            held[number] = "names a restricted dataset next to a number" if restricted else "looks like it holds a secret"
            continue
        written[number] = rel
    return written, held


def main():
    reviews = issue_forms.open_issues("review")
    if not reviews:
        return
    written, held = take(reviews)
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    for n, rel in written.items():
        issue_forms.close(n, f"Thanks! Your review is filed as [`{rel}`](https://github.com/{repo}/blob/main/{rel}) "
                             "and listed on the manuscript's page. Reviews are suggestions, and listing guarantees no authorship: "
                             "the people involved negotiate it.")
        print(f"review #{n} filed as {rel}")
    for n, reason in held.items():
        issue_forms.close(n, f"This review wasn't filed: it {reason}. Please fix that and share it again.")
        print(f"review #{n} held: {reason}")


if __name__ == "__main__":
    main()
