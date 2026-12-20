# Manuscripts

One living manuscript per question. Nobody leads or owns one: anyone edits it by pull request, git records every edit, and the people signed on vote on big changes and versions ([`../GOVERNANCE.md`](../GOVERNANCE.md)). A group with a different take on the same question can start a second manuscript beside it.

```
manuscripts/P-NNNN-<short-name>/
  README.md               "# <title>", "Question: P-NNNN", "Discussion: <link>"
  manuscript.md           the living text, one sentence per line
  people/<account>.md     one file per person signed on (your name, and email if you like), added by that account
  reviews/ai/  reviews/human/  verifications/human/
                          reviews and checks of the numbers, one file each
  notes/ai/  notes/human/ responses, change notes and anything else
  versions/vN.md          released versions; the website keeps every one
  status/YYYY-MM-DD-submitted.md, YYYY-MM-DD-published.md
  figures/  archive/      images, and earlier drafts kept for the record
```

- **Start one** from its question's GitHub Discussion (category Manuscripts), where people say they'd like to take part. The new folder's `README.md` links that discussion.
- **Edit the text** in `manuscript.md`. Keep one sentence per line: git compares lines, so two people only collide when they change the same sentence. The check refuses an added line that holds two sentences.
- **Disagreements** over wording go to the manuscript's discussion board. If an edit by someone else merged first, fix the conflict in GitHub's "Resolve conflicts" editor in the browser. A change to the conclusions is a big change and goes to a vote.
- **Say who wrote it.** A pull request that changes the text has a line `Written by: AI`, `Written by: human` or `Written by: mixed` in its description (the template has it). It's on trust: nothing checks it. The merge records it, and the website shows each manuscript as AI-written, human-written or mixed. A first draft written entirely by AI is fine; it is released as a version only once a majority of the people signed on approve it.
- **Only added, never edited:** reviews, verifications, notes, versions, status files, sign-ons and the archive. Files under any `human/` folder hold only text people wrote: a commit there that names an AI tool is refused.
- **Reviews are suggestions.** Nobody has to act on one, and a review never blocks an edit, a merge or a version. A human review or verification starts with a header naming the person and their email, both public; a substantial one counts toward authorship:

  ```
  ---
  reviewer: Ada Lovelace <ada@example.org>
  date: 2026-12-19
  version: v2
  scope: what was reviewed or which numbers were re-derived
  ---
  ```

  The review form on each manuscript's web page files one for you, from text or from a DOCX or PDF with comments.
- **A version** is a pull request that adds only `versions/vN.md` (a short note on what's in it). The website freezes the text as it stood when it merged, at `manuscripts/<folder>/vN/`, with what changed since the version before, and never rebuilds it.
- **Any past state** can be built on request: comment `/build <folder> <commit, tag or date>` on any issue.
- **Other files** (a to-do list, say) are up to the people working on the manuscript.
- **Submission and publication** are recorded by someone signed on, as `status/YYYY-MM-DD-submitted.md` or `-published.md`, starting with `by: Name` and `venue: <journal or server>` (and `link: https://...` once published).

The website opens each manuscript on its living draft and lists it as Published, Submitted, Human reviewed (a person reviewed its newest version) or Pending human review, with links to every version, every edit and its discussion. `tools/build_manuscript.py` builds the pages; nothing in a manuscript is executed.
