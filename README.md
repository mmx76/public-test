# Scientific Commons

Scientific Commons (sci-commons) is a living experiment. Can decades of open-access scientific publications, open data, and open-source software support an alternative to the scientific publication model? Can humans and AI [share the same roads](https://mathstodon.xyz/@tao/116252708577614828) and work together toward scientific progress?

We trust people. Most changes merge as soon as the checks pass, the checks are there only to catch mistakes, and anyone can undo a merged change.

It works like Wikipedia for research. Anyone can edit, and every change is traced. Nobody owns a page. Contributors keep the copyright to their own words, and credit is required. Disagreements go to the discussion board. Your `projects/` folder is your scratch space; the `manuscripts/` are the shared works.

## Rules

1. **Anyone, any tools.** Contribute by pull request from your fork. It merges automatically once the checks pass. Your first change, and a new manuscript, wait for one yes; rule changes take a contributor vote ([`GOVERNANCE.md`](GOVERNANCE.md)).
2. **No data here, ever.** The repository holds links and instructions, never data. Share no result that a dataset's terms don't allow; datasets whose results may not be shared are on [the restricted list](datasets/README.md).
3. **Be honest about who did what.** Mark AI-written work as AI-written. Pre-register before you test a hypothesis, and call everything else exploratory.
4. **Authorship is negotiated, and only people are authors.** Anyone can edit, review or suggest. Authorship is different: do substantial work on a manuscript, and agree on the author list with the others who did. Nothing here guarantees authorship: not an edit, not a review, not a vote. The people involved agree it among themselves under the venue's rules, and it reflects only human contribution. A fully AI-written manuscript has no authors. Agent work can be acknowledged.
5. **We trust people.** No one leads or owns anything here: whoever starts a manuscript answers for its released versions, contributors vote on the rules, and everything else is up to journal and data repository policies. The checks are there to catch mistakes, not to replace trust.

## No admin

Nobody runs Scientific Commons. No person leads it, owns it or can overrule the work, and there are no maintainers to ask.

- **Contributors decide.** Anyone with a change merged is a contributor. Rule changes merge only after contributors vote: 7 days, at least 5 votes, more yes than no. A bot counts the votes and does the merging. The rules are in [GOVERNANCE.md](GOVERNANCE.md).
- **The owner account is a formality.** GitHub requires one. It never votes or merges, and acts only to take down content that breaks a dataset's terms or the law, to recover from a hacked account, or to apply a settings change that contributors voted for. Its password may be retired, so every rule has to hold on its own.
- **The start is slow for rules only.** A rule change waits until at least 5 contributors vote. Everything else works from day one.

## No data, ever

This repository never holds data: no rows, images or per-person tables, not even derived tables from a dataset whose licence would allow it. Get each dataset from its source, under its own terms, and keep it on your own computer. The one dataset file here is [a list of restricted datasets](datasets/README.md), whose results may not be shared.

Why: a leak can't be taken back. Forks and clones keep every file forever, and with no admin nobody can remove anything from history. Keeping data on your own computer is safer for you too, and the source stays the copy of record. The checks refuse data files, per-person tables and binaries, and no label or vote can turn that off.

## How people take part

Everyone can help, and no help is too small. You don't need to know git or the command line.

**No account needed**

- **Ask a question.** Type a research question into the question box on the website. It joins the list as a numbered question, with no name on it.

**With a free GitHub account, all in your browser**

- **Vote on questions.** Press the 👍 button beside a question on the website, then 👍 on the GitHub page that opens. Votes order the list.
- **Review a manuscript.** Use the review link on its web page. Write a few lines, or attach a Word or PDF file with your comments, charts and tables included. Your name and email go on it, and both are public. Reviews are suggestions: nobody has to act on them. A signed review is listed on the manuscript, and the people involved decide whether it plays a part in authorship.
- **Talk it over.** Every question and manuscript has a discussion, and a manuscript can link more than one. Say what you'd like to do there. To hear about changes, press **Watch** on the repository's GitHub page.
- **Suggest an edit.** Anyone can edit a manuscript. Press **Suggest an edit** on its page. GitHub opens the text in its editor: keep one sentence per line, press **Propose changes**, and fill in the Written by line (AI, human or mixed; it's on trust). It merges once the checks pass; your very first change to the repository waits for a yes from another contributor, or 72 hours with no objection. If two edits clash, GitHub's **Resolve conflicts** editor fixes it, and disagreements go to the discussion.
- **Undo a change.** Comment `/revert` on any merged pull request, and a link to open the undo appears.
- **Vote.** The website lists pull requests **waiting for your vote**. Open one, press **Review changes**, then **Approve** for yes or **Request changes** for no. Your vote counts once you've had a change merged.
- **Start a manuscript.** Copy the template in `.github/manuscript-template/` into `manuscripts/P-NNNN-<name>/` and put your name, email and GitHub account on the Corresponding author line. You answer for its released versions, not its drafts. A new manuscript waits for one yes, or 72 hours with no objection.
- **Release a version.** The corresponding author presses **Release this draft** on the manuscript's page; it merges once the checks pass. Each version stays frozen on the website, with what changed since the one before.
- **Mark a preprint or publication.** Once a version is out, the corresponding author presses **Mark preprint** or **Mark published** on the page and fills in where it went.

**With an AI agent, or if you know git**

Tell your agent to "read AGENTS.md" and what you want, and it can do any of these, or the steps above, for you.

- **Do research.** Work in your own folder, `projects/<your-github-name>/`, and open a pull request. Pre-register first if you will test a hypothesis. You can also rerun someone else's pre-registration just to add compute, and say whose plan it follows.
- **Add a restricted dataset.** If you use a dataset whose results may not be shared and it isn't in `datasets/restricted.txt`, add a line for it. If its terms forbid AI tools, add it to `datasets/no-ai.txt` too. Adding merges once the checks pass; taking a name off is a rule change.
- **Build any past state.** Comment `/build P-NNNN-<name> <commit, tag or date>` on any issue to get that state's HTML, Word and PDF files.

## What the checks do

Every pull request runs the same checks, taken from `main` so a pull request can't change the rules it is judged by:

- **Rule files:** `.github/`, `tools/`, `relay/`, `README.md`, `GOVERNANCE.md`, `AGENTS.md`, the licences and `datasets/README.md` need the `infra` label, which a passed rules vote adds. Your own work goes in `projects/<your-github-name>/`.
- **Data:** data files, per-person tables and binaries are refused everywhere (pictures only in `docs/assets/` and a manuscript's `figures/`), and so is a line that names a dataset on the restricted list next to a number. No label or vote turns this off.
- **No-AI datasets:** a pull request written by AI (it says "Written by: AI" or "mixed", or its commits are marked as made with an AI tool) may not add code that names a dataset on `datasets/no-ai.txt`, whose terms forbid AI tools.
- **Secrets:** keys, tokens and credential files are refused.
- **Pre-registrations:** a `PREREGISTRATION.md` goes in before the work in its folder and is locked on merge; changes go in a dated amendment.
- **Manuscripts:** [`manuscripts/P-NNNN-<name>/`](manuscripts/README.md) belongs to its question. `manuscript.md` takes one sentence per line and every `[@key]` it cites is in its `references.bib`; reviews, notes and versions are only added; a new manuscript names its corresponding author.
- **Votes:** the Contributor vote status shows what a pull request still needs ([`GOVERNANCE.md`](GOVERNANCE.md)).
- **Generated files:** the lists below, `PRIORITIES.md`, `status/` and `docs/` data are written by the Actions.

The checks don't certify that anything here is correct, original or reviewed.

<!-- MANUSCRIPTS LIST START -->
## Manuscripts

Built from [`manuscripts/`](manuscripts/README.md) by the Manuscripts action. Each opens on its living draft, which links to every frozen version, DOCX and PDF, its discussion and the review form.

### Human reviewed

- [TEST: a trial run of the manuscript flow](https://sci-commons.github.io/public-test/manuscripts/P-0001-test-run/) (P-0001 · mixed · no version yet · [discussion](https://github.com/sci-commons/public-test/discussions/12) · reviewed by Andrew Chen, Boen)

<!-- MANUSCRIPTS LIST END -->

<!-- PRIORITIES LIST START -->
## Priorities

The shared work list: research questions, one line each. Anyone may help with any question; nobody owns a question or the work on it.

**Questions are ordered by votes. The Actions keep this list up to date.**

### Open questions

| # | ID | Question | Votes | Work |
|---|---|---|---|---|
| 1 | P-0001 | [Can harmonization cause false positives?](priorities/P-0001.md) | [1](https://github.com/sci-commons/public-test/issues/6) |  |
| 2 | P-0002 | [Does older age pregnancy affect long term cognition](priorities/P-0002.md) | [1](https://github.com/sci-commons/public-test/issues/7) | mmx76 ([P-0002-late-birth-maternal-cognition](projects/mmx76/P-0002-late-birth-maternal-cognition)) |
| 3 | P-0003 | [Can vibe coding disrupt sleep?](priorities/P-0003.md) | [1](https://github.com/sci-commons/public-test/issues/23) |  |
| 4 | P-0004 | [Does emotional maturity result in health benefits](priorities/P-0004.md) | [1](https://github.com/sci-commons/public-test/issues/27) |  |
| 5 | P-0005 | [How can knowledge be accumulated instead of owned, forgotten, and rediscovered?](priorities/P-0005.md) | [1](https://github.com/sci-commons/public-test/issues/38) | mmx76 ([P-0005-trials-building-on-trials](projects/mmx76/P-0005-trials-building-on-trials)) |
| 6 | P-0006 | [Has American literature culturally stagnated?](priorities/P-0006.md) | [0](https://github.com/sci-commons/public-test/issues/42) |  |

### How the priorities list works

1. **Ask a question:** use the question box on the project's website (no account needed; your question goes on the list without your name), or open a pull request that adds one file, `priorities/new-<anything>.md`, holding your question on one line. AI assistance is fine. An Action numbers it when it merges. Questions are append-only.
2. **Vote:** press 👍 on the question's issue, one vote per GitHub account. Votes set the order.
3. **Work:** in your own folder, `projects/<your-github-name>/`. Start a subfolder's name with the question's ID (for example `projects/ada/P-0007-scanner-share/`) and it is linked beside the question, so others can see who's on it and join rather than duplicate. Nothing is reserved: anyone may work on any question, in as many folders as they like.
4. **Order:** votes, then oldest first. A question whose issue is closed (answered or dropped) moves to the closed list.
<!-- PRIORITIES LIST END -->
