#!/usr/bin/env python3
"""Build a web page for each pre-registration, for the website.

Every projects/<account>/<folder>/PREREGISTRATION.md gets
docs/preregistrations/<account>/<folder>/index.html: the plan, then each dated
AMENDMENT-YYYY-MM-DD.md beside it, oldest first, under a box with its question,
status, lock date, the results posted for it and a link to the files on GitHub.

The plan files are only read, never changed, so a locked plan stays exactly as
it was merged. Nothing in them is executed: pandoc reads Markdown with raw HTML
and raw LaTeX turned off, in its sandbox, HTML comments (the template's notes)
are dropped, and pictures from the repository are left out. A page for a plan
that is gone is removed.

  python3 tools/build_preregs.py --publish docs/preregistrations
"""
import argparse
import html
import pathlib
import posixpath
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_manuscript as bm  # noqa: E402
import build_priorities as bp  # noqa: E402
from commons import ROOT, numbered, question_of  # noqa: E402

READER = "markdown-raw_tex-raw_attribute-raw_html"
AMENDMENT = re.compile(r"^AMENDMENT-(\d{4}-\d{2}-\d{2})\.md$")


LINK = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)([^)]*)\)")


def clean(text, folder="", repo=""):
    """Plan text pandoc may read: HTML comments dropped, pictures from the repository left out, and links to
    files in the repository (relative to the plan's folder) pointed at those files on GitHub."""
    text = bm.safe(re.sub(r"<!--.*?-->", "", text, flags=re.S), [])
    if not (folder and repo):
        return text

    def fix(m):
        target = m.group(2).strip("<>")
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#|/)", target, re.I):
            return m.group(0)
        path, _, anchor = target.partition("#")
        where = posixpath.normpath(posixpath.join(folder, path))
        if where.startswith(".."):
            return m.group(0)
        url = f"https://github.com/{repo}/blob/main/{where}" + (f"#{anchor}" if anchor else "")
        return f"[{m.group(1)}]({url}{m.group(3)})"
    return LINK.sub(fix, text)


def top_box(folder, info, repo, question):
    """The box above a plan: question, status, lock date, results and links."""
    e = html.escape
    pid = folder.split("/")[-1][:6]
    gh = f"https://github.com/{repo}"
    lines = [f'<p class="crumb"><a href="../../../">Scientific Commons</a> · pre-registration by {e(folder.split("/")[1])}</p>']
    if question:
        lines.append(f"<p><b>{e(pid)}:</b> {e(question)}</p>")
    status = info.get("status", "Planned")
    locked = str(info.get("locked", ""))[:10]
    lines.append(f'<p class="tags"><span>{e(status)}</span>' + (f"<span>locked {e(locked)}</span>" if locked else
                                                                 "<span>not locked yet</span>") + "</p>")
    runs = [r for r in info.get("results", []) if re.fullmatch(r"projects/[\w.-]+/[\w.-]+/RESULTS\.md", r.get("path", ""))]
    if runs:
        links = " · ".join(f'<a href="{gh}/blob/main/{e(r["path"])}">results by {e(r["user"])}</a>' for r in runs)
        lines.append(f"<p>{links}</p>")
    names = [n for n in info.get("manuscripts", []) if re.fullmatch(r"[\w.-]+", n)]
    if names:
        lines.append("<p>Manuscripts: " + " · ".join(f'<a href="../../../manuscripts/{e(n)}/">{e(n)}</a>' for n in names)
                     + "</p>")
    lines.append(f'<p class="meta"><a href="{gh}/tree/main/{e(folder)}">All files on GitHub</a> · '
                 f'<a href="{gh}/commits/main/{e(folder)}/PREREGISTRATION.md">history</a>. The plan locked when it '
                 "merged; changes come as dated amendments below it.</p>")
    return '<nav class="ms">' + "\n".join(lines) + "</nav>\n"


def build(folder, info, out, repo, question):
    """One plan's page in out/index.html."""
    src = ROOT / folder
    title = f"{folder.split('/')[-1]}: pre-registration"
    parts = [clean(bm.read(src / "PREREGISTRATION.md"), folder, repo).strip()]
    for p in sorted((q for q in src.iterdir() if AMENDMENT.match(q.name)), key=lambda q: q.name):
        day = AMENDMENT.match(p.name).group(1)
        parts.append(f"## Amendment, {day}\n\n" + clean(bm.read(p), folder, repo).strip())
    out.mkdir(parents=True, exist_ok=True)
    md, top, head = out / "plan.md", out / "top.html", out / "style.html"
    md.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    top.write_text(top_box(folder, info, repo, question), encoding="utf-8")
    head.write_text(bm.PAGE_CSS, encoding="utf-8")
    try:
        subprocess.run(["pandoc", "--sandbox", str(md), "-f", READER, "--standalone", "--mathml",
                        "--metadata", f"pagetitle={title}", "--include-before-body", str(top),
                        "--include-in-header", str(head), "-o", str(out / "index.html")],
                       check=True, capture_output=True, text=True)
        bm.defang(out / "index.html")
    finally:
        for f in (md, top, head):
            f.unlink(missing_ok=True)


def publish(outdir):
    """Every plan's page under outdir/<account>/<folder>/, and no page for a plan that is gone."""
    if not shutil.which("pandoc"):
        print("pandoc is not installed; no pages built")
        return []
    outdir = pathlib.Path(outdir)
    pre = bp.preregistrations()
    questions = {pid: question_of(path) for pid, path in numbered().items()}
    repo = bm.repo_name()
    built = []
    for folder, info in sorted(pre.items()):
        account, name = folder.split("/")[1:3]
        build(folder, info, outdir / account / name, repo, questions.get(name[:6], ""))
        built.append(f"{account}/{name}")
    if outdir.is_dir():
        for d in sorted(outdir.glob("*/*/")):
            if f"{d.parent.name}/{d.name}" not in built:
                shutil.rmtree(d)
        for d in outdir.iterdir():
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
    print(f"built {len(built)} pre-registration page(s)")
    return built


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", metavar="DIR", default="docs/preregistrations")
    publish(ROOT / ap.parse_args().publish)


if __name__ == "__main__":
    main()
