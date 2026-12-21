# Manuscripts

Each manuscript is one living file, `manuscript.md` in Markdown or `manuscript.qmd` in Quarto, in a folder that starts with its question's number. A question can have several manuscripts: a group with a different take starts its own beside the others. Anyone edits it by pull request and git records every edit. Nobody owns it: a version is released once another contributor says yes ([`../GOVERNANCE.md`](../GOVERNANCE.md)).

**How a manuscript works** (the same two lines sit beside the buttons on each manuscript's page):

1. **Edit:** Anyone can suggest an edit. It merges once the checks pass, and anyone can undo a merged change with /revert.
2. **Release:** Anyone can propose a version; it's released once another contributor says yes. Whoever submits a version answers for it, not for drafts.

```
manuscripts/P-NNNN-<short-name>/
  README.md               "# <title>", "Question: P-NNNN",
                          and any number of "Discussion: <link>" lines
  manuscript.md           the living text, one sentence per line
                          (or manuscript.qmd, in Quarto)
  references.bib          the papers it cites as [@key]
  reviews/ai/  reviews/human/  verifications/human/
                          reviews and checks of the numbers, one file each
  notes/ai/  notes/human/ responses, change notes and anything else
  versions/vN.md          released versions; the website keeps every one
  status/YYYY-MM-DD-preprint.md, YYYY-MM-DD-published.md
  figures/  archive/      images, and earlier drafts kept for the record
```

- **Start one** with the **Start a manuscript** link on the website: GitHub opens the new folder's `README.md` from the template, and you fill in the question's number where it says P-XXXX and the folder's short name. List the pre-registrations it reports under its heading, then add `manuscript.md` (or `manuscript.qmd`) and, if it cites anything, `references.bib`. Or copy them yourself from [`.github/manuscript-template/`](../.github/manuscript-template/). Nobody owns the manuscript, you included. A new manuscript merges once the checks pass; if it breaks the one-sentence-per-line rule or cites a key that isn't in `references.bib`, the checks only warn, so it can be tidied later. Every question and every manuscript gets its own GitHub Discussion automatically; add `Discussion:` lines to the `README.md` to link more.
- **Edit the text** in `manuscript.md`. Keep one sentence per line: git compares lines, so two people only collide when they change the same sentence. The check refuses an added line that holds two sentences.
- **Quarto** works too, as `manuscript.qmd`. Its code is shown, never run.
- **Prefer Word?** Download the DOCX, edit it with Track Changes on, and ask your agent to apply your changes.
- **Cite** a paper as `[@key]`, with its entry in the manuscript's `references.bib` (reference managers and Google Scholar export BibTeX). The check refuses a key that isn't there, and the website lists the references at the end of the text.
- **Edits merge once the checks pass.** Your very first change to the repository waits for one yes, or 7 days with no objection. Anyone can comment `/revert` on a merged pull request to open an undo, and the **Recent changes** link under each living draft lists every edit, who made it and when. To hear about changes, press **Watch** on the repository's GitHub page.
- **Disagreements** over wording go to the manuscript's discussion board. If an edit by someone else merged first, fix the conflict in GitHub's "Resolve conflicts" editor in the browser.
- **If a manuscript goes quiet**, anyone may carry on in it, or copy the draft into a new manuscript and carry on, crediting the original, as the CC BY licence allows. That's welcome, not rude.
- **Say who wrote it.** A pull request that changes the text has a line `Written by: AI`, `Written by: human` or `Written by: mixed` in its description (the template has it). It's on trust: nothing checks it. The merge records it, and the website shows each manuscript as AI-written, human-written or mixed. A first draft written entirely by AI is fine.
- **Only added, never edited:** reviews, verifications, notes, versions, status files and the archive. Text written with AI tools goes under `ai/`, and text people wrote themselves under `human/`; text a person and an AI wrote together goes under `ai/` with a `written-by: mixed` line in its header, and the page shows it as mixed; this is on trust.
- **Reviews are suggestions.** Nobody has to act on one, and a review never blocks an edit, a merge or a version. A name is optional: a human review or verification may start with a header naming the person, and their email if they like, both public; a signed one is listed by name on the manuscript's page, and an unsigned one shows as anonymous:

  ```
  ---
  reviewer: Ada Lovelace <ada@example.org>
  date: 2026-12-19
  version: v2
  scope: what was reviewed or which numbers were re-derived
  ---
  ```

  The review form on each manuscript's web page files one for you, from text or from a DOCX or PDF with comments, charts and tables.
- **Respond to a review** with the **Respond** link under it on the manuscript's page: GitHub's editor opens a new note with the header already filled in. Or add a file in `notes/ai/` or `notes/human/` whose header names the review by its file name. The page shows each review and response as a short preview, with a link to the whole text, and the response right under its review:

  ```
  ---
  responds-to: 2026-12-19-review-12.md
  ---
  ```
- **A version** is a pull request that adds only `versions/vN.md` (a short note on what's in it); the **Release this draft** button opens it. It merges once another contributor says yes. The website freezes the text as it stood when it merged, at `manuscripts/<folder>/vN/`, with what changed since the version before, and never rebuilds it.
- **Any past state** can be built on request: comment `/build <folder> <commit, tag or date>` on any issue.
- **Other files** (a to-do list, say) are up to the people working on the manuscript.
- **Preprint and Published badges** are for released versions only. Whoever posted it adds `status/YYYY-MM-DD-preprint.md` or `-published.md`, starting with `by: Name`, `venue: <server or journal>` and `version: vN` (a released version), and `link: https://...` once it's out. The check refuses a status that names no released version, so only a released version is ever posted as the commons' work.
- **Check your target journal's preprint policy before you release a version.** A few journals refuse papers that are already public, and a draft on GitHub may not count as a preprint server, so posting each released version to a real preprint server fits the usual rules best.

## Authorship

Living drafts have no owner and no authors. The signed reviews and checks of the numbers listed on each page are the credit a draft carries. Human review and verification shape a draft, over time, into something that can be submitted. Authorship is optional, and it only comes up when someone wants to submit a version.

## Deciding authors

When someone wants to submit a version, who the authors are is decided in the manuscript's discussion, among the people who did the work. Some things that help, as guidance, not checks:

1. **Criteria:** [CRediT roles](https://credit.niso.org/), such as conceptualization, methodology, software, formal analysis, writing and review, so "substantial" means the same thing to everyone.
2. **The record:** git history and the signed reviews show who did what, so nobody argues from memory.
3. **Time to speak up:** post the proposed author list in the discussion and leave it open a week for concerns.
4. **Thanks for the rest:** acknowledge by name everyone who contributed but isn't an author.
5. **Only people:** an agent is never an author.

The website opens each manuscript on its living draft and lists it as Published, Preprint, Human reviewed (a person reviewed its newest version; only signed human reviews count, never anonymous, AI-written or mixed ones) or Pending human review, with links to every version, every edit and its discussion. `tools/build_manuscript.py` builds the pages; nothing in a manuscript is executed.
