#!/usr/bin/env python3
"""Copy the README's opening and its sections for people into the website, so the two never drift.

The website (docs/index.html) holds a block between <!-- README START --> and <!-- README END -->.
This script rebuilds that block from README.md: the opening paragraphs and the sections named in
SECTIONS, turned from Markdown into plain HTML. Links to files in the repository point at GitHub.

Usage:
  python3 tools/build_site.py          rewrite the block in docs/index.html
  python3 tools/build_site.py --check  exit 1 if the block is out of date
The Maintain action runs it after every merge to main; a test checks it too.
"""
import argparse
import html
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(os.environ.get("SCI_COMMONS_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
README = ROOT / "README.md"
PAGE = ROOT / "docs" / "index.html"
START, END = "<!-- README START -->", "<!-- README END -->"
SECTIONS = ("Rules", "No admin", "No data, ever", "How people take part")


def link(text, url):
    """A link; repository paths become GitHub links that the page completes with its own repository."""
    if re.match(r"https?://", url):
        return f'<a href="{html.escape(url, quote=True)}">{text}</a>'
    path = url.lstrip("./").split("#")[0]
    kind = "tree" if path.endswith("/") or "." not in pathlib.PurePosixPath(path).name else "blob"
    return f'<a class="repo" data-path="/{kind}/main/{html.escape(path, quote=True)}" href="#">{text}</a>'


def inline(text):
    """Markdown inline code, links and bold, as HTML; everything else is escaped."""
    codes = []

    def keep_code(m):
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\0{len(codes) - 1}\0"

    text = re.sub(r"`([^`]+)`", keep_code, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: link(m.group(1), html.unescape(m.group(2))), text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\0(\d+)\0", lambda m: codes[int(m.group(1))], text)


def blocks(markdown):
    """Paragraphs, numbered lists and bulleted lists, as HTML."""
    out, para, items, kind = [], [], [], None

    def flush():
        nonlocal para, items, kind
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
        if items:
            tag = "ol" if kind == "ol" else "ul"
            out.append(f"<{tag}>\n" + "\n".join(f"  <li>{inline(i)}</li>" for i in items) + f"\n</{tag}>")
        para, items, kind = [], [], None

    for line in markdown.splitlines():
        s = line.strip()
        m_ol, m_ul = re.match(r"^\d+\.\s+(.*)$", s), re.match(r"^[-*]\s+(.*)$", s)
        if not s or s.startswith("<!--"):
            flush()
        elif m_ol or m_ul:
            new = "ol" if m_ol else "ul"
            if para or (kind and kind != new):
                flush()
            kind = new
            items.append((m_ol or m_ul).group(1))
        elif items:
            items[-1] += " " + s
        else:
            para.append(s)
    flush()
    return "\n".join(out)


def sections(readme):
    """{heading: body} for each '## ' section, and the opening before the first one."""
    body = readme.split("\n", 1)[1] if readme.startswith("# ") else readme
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    found = {name.strip(): text for name, text in zip(parts[1::2], parts[2::2])}
    return parts[0], found


AGENT_BOX = """<div class="agent">
<h2 style="margin-top:0">Tell your agent</h2>
<p>Paste this into any AI agent that can use GitHub. No sign-up and no special tools: the rules are one public file.</p>
<pre id="agent-prompt">Read https://github.com/sci-commons/sci-commons/blob/main/AGENTS.md and follow it. Then help me contribute to Scientific Commons: fork the repository, pick a question from its priorities list (or the one I name), work only in projects/&lt;my GitHub name&gt;/, keep any data on my computer, and open a pull request that says "Written by: AI". If a check fails, fix it or tell me why.</pre>
<button id="agent-copy" type="button">Copy</button>
</div>"""


def render(readme):
    opening, found = sections(readme)
    out = [blocks(opening), AGENT_BOX]
    for name in SECTIONS:
        if name in found:
            out.append(f"<h2>{html.escape(name)}</h2>\n" + blocks(found[name]))
    return "\n\n".join(out)


def rebuilt(page, readme):
    if START not in page or END not in page:
        sys.exit(f"docs/index.html needs the markers {START} and {END}")
    a, b = page.index(START) + len(START), page.index(END)
    return page[:a] + "\n" + render(readme) + "\n" + page[b:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    page, readme = PAGE.read_text(encoding="utf-8"), README.read_text(encoding="utf-8")
    new = rebuilt(page, readme)
    if a.check:
        if new != page:
            print("docs/index.html is out of date with README.md: run python3 tools/build_site.py")
            sys.exit(1)
        print("docs/index.html matches README.md")
        return
    if new != page:
        PAGE.write_text(new, encoding="utf-8")
        print("rebuilt the README part of docs/index.html")


if __name__ == "__main__":
    main()
