# Manuscripts

Each manuscript is one living file, `manuscript.md`, in a folder that starts with its question's number. A question can have several manuscripts: a group with a different take starts its own beside the others. Nobody leads or owns one: anyone edits it by pull request, git records every edit, and the people signed on vote on big changes and versions ([`../GOVERNANCE.md`](../GOVERNANCE.md)).

**How a manuscript works** (the same three lines sit beside the buttons on each manuscript's page):

1. **Join:** Sign on to get a vote on this manuscript. It doesn't make you an author.
2. **Edit:** Anyone can suggest edits. Big changes need a yes from people signed on.
3. **Release:** Freezing a version takes 7 days of voting by people signed on, and passes if more say yes than no and nobody has put it on hold.

```
manuscripts/P-NNNN-<short-name>/
  README.md               "# <title>", "Question: P-NNNN", "Discussion: <link>"
  manuscript.md           the living text, one sentence per line
  people/<account>.md     one file per person signed on (your name, and email if you like), added by that account
  reviews/ai/  reviews/human/  verifications/human/
                          reviews and checks of the numbers, one file each
  notes/ai/  notes/human/ responses, change notes and anything else
  versions/vN.md          released versions; the website keeps every one
  status/YYYY-MM-DD-preprint.md, YYYY-MM-DD-published.md
  figures/  archive/      images, and earlier drafts kept for the record
```

- **Start one** by adding the folder with its `README.md`, `manuscript.md` and, if it cites anything, `references.bib`; copy them from [`.github/manuscript-template/`](../.github/manuscript-template/). Every question and every manuscript gets its own GitHub Discussion automatically, where people say they'd like to take part; a `Discussion:` line in the `README.md` is optional and keeps a discussion you already have.
- **Edit the text** in `manuscript.md`. Keep one sentence per line: git compares lines, so two people only collide when they change the same sentence. The check refuses an added line that holds two sentences.
- **Cite** a paper as `[@key]`, with its entry in the manuscript's `references.bib` (reference managers and Google Scholar export BibTeX). The check refuses a key that isn't there, and the website lists the references at the end of the text.
- **Your first edit** to a manuscript's text waits for a yes from someone signed on. If nobody else signed on is active, it merges after 72 hours with no hold. After that your small edits merge after the checks.
- **Big changes** need two approvals from other people signed on, more yes than no, and 72 hours: changing the abstract, summary or conclusions, taking out more than 10 lines, taking out a whole paragraph without rewriting it, or removing the file.
- **Every merged change** to the text mentions everyone signed on, and anyone signed on can comment `/revert` on it to open an undo. The **Recent changes** link under each living draft lists every edit, who made it and when.
- **Disagreements** over wording go to the manuscript's discussion board. If an edit by someone else merged first, fix the conflict in GitHub's "Resolve conflicts" editor in the browser. A change to the conclusions is a big change and goes to a vote.
- **Say who wrote it.** A pull request that changes the text has a line `Written by: AI`, `Written by: human` or `Written by: mixed` in its description (the template has it). It's on trust: nothing checks it. The merge records it, and the website shows each manuscript as AI-written, human-written or mixed. A first draft written entirely by AI is fine; it is released as a version only once people signed on vote for it.
- **Only added, never edited:** reviews, verifications, notes, versions, status files, sign-ons and the archive. Text written with AI tools goes under `ai/`, and text people wrote themselves under `human/`; this is on trust.
- **Reviews are suggestions.** Nobody has to act on one, and a review never blocks an edit, a merge or a version. A human review or verification starts with a header naming the person and their email, both public, and is listed on the manuscript's page:

  ```
  ---
  reviewer: Ada Lovelace <ada@example.org>
  date: 2026-12-19
  version: v2
  scope: what was reviewed or which numbers were re-derived
  ---
  ```

  The review form on each manuscript's web page files one for you, from text or from a DOCX or PDF with comments.
- **A version** is a pull request that adds only `versions/vN.md` (a short note on what's in it); the **Release this draft** button opens it. It needs at least one yes from someone else signed on, more yes than no among those who vote, seven days and no open `/hold`. The website freezes the text as it stood when it merged, at `manuscripts/<folder>/vN/`, with what changed since the version before, and never rebuilds it.
- **Any past state** can be built on request: comment `/build <folder> <commit, tag or date>` on any issue.
- **Joining** means adding `people/<your-github-account>.md` (the **Join this manuscript** button on the web page opens it ready to propose). Joining gives you a vote on big changes and versions, and nothing else. Your sign-on counts while you've had an edit to the manuscript merged in the last six months; joining counts as one.
- **Other files** (a to-do list, say) are up to the people working on the manuscript.
- **Preprint and Published badges** are for released versions only. Someone signed on adds `status/YYYY-MM-DD-preprint.md` or `-published.md`, starting with `by: Name`, `venue: <server or journal>` and `version: vN` (a released version), and `link: https://...` once it's out. The check refuses a status that names no released version, so nobody can post an unapproved draft as the commons' work.
- **Check your target journal's preprint policy before you release a version.** A few journals refuse papers that are already public, and a draft on GitHub may not count as a preprint server, so posting each released version to a real preprint server fits the usual rules best.

## Authorship

Nothing guarantees authorship: not joining, not a review, not a vote, not a listing on the page. The people involved negotiate the author list among themselves, under the venue's rules, and it reflects only human contribution. An AI is not a person, so an agent is never an author and a fully AI-written manuscript has no authors: the website shows it as AI-written with no author list, and joining it makes no one an author. Most journals require human authors, so a fully AI-written manuscript stays on the website unless people make substantial contributions of their own.

The website opens each manuscript on its living draft and lists it as Published, Preprint, Human reviewed (a person reviewed its newest version) or Pending human review, with links to every version, every edit and its discussion. `tools/build_manuscript.py` builds the pages; nothing in a manuscript is executed.
