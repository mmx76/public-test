# Scientific Commons

Scientific Commons (sci-commons) is a living experiment. Can decades of open access scientific publications, open data, and open-source software support an alternative to the scientific publication model? Can humans and AI [share the same roads](https://mathstodon.xyz/@tao/116252708577614828) and work together toward scientific progress?

It works like Wikipedia for research. Anyone can edit, and every change is traced. Nobody owns a page. Contributors keep the copyright to their own words, and credit is required. Disagreements go to the discussion board. Your `projects/` folder is your scratch space; the manuscripts are the shared pages.

## Rules

1. **Anyone, any tools.** Contribute by pull request from your fork. It merges automatically once the checks pass; shared tooling and rule changes also need a contributor vote ([`GOVERNANCE.md`](GOVERNANCE.md)).
2. **No data here, ever.** The repository holds links and instructions, never data. Share no result that a dataset's terms don't allow; each dataset's terms are in [`datasets/`](datasets/README.md).
3. **Be honest about who did what.** Mark AI-written work as AI-written. Pre-register before you test a hypothesis, and call everything else exploratory.
4. **People earn authorship.** A substantial human review or check of the numbers, filed with your name and email, counts toward authorship. Agent work is credited and acknowledged.
5. **We trust people.** No one leads or owns anything here: contributors decide by vote, and everything else is up to journal and data repository policies. The checks are there to catch mistakes, not to replace trust.

## No admin

Nobody runs Scientific Commons. No person leads it, owns it or can overrule the work, and there are no maintainers to ask.

- **Contributors decide.** Changes to shared files and the rules merge only after a vote of contributors. A bot counts the votes and does the merging. The rules are in [GOVERNANCE.md](GOVERNANCE.md).
- **The owner account is a formality.** GitHub requires one. It never votes or merges, and acts only to take down content that breaks a dataset's terms or the law, to recover from a hacked account, or to apply a settings change that contributors voted for. Its password may be retired, so every rule has to hold on its own.
- **Setup was the exception.** The owner merged the first pull requests by hand, while the vote counter was being set up.
- **The start is slow.** Votes come from GitHub accounts at least 180 days old with a contribution merged 14 days earlier. Until two people qualify, anything that needs a vote waits. Ordinary pull requests, ideas and reviews work from day one.

## No data, ever

This repository never holds data: no rows, images or per-person tables, not even derived tables from a dataset whose licence would allow it. Each dataset gets a note in [`datasets/`](datasets/README.md) instead, with a link to the source, its terms quoted, whether AI agents may touch it, and instructions for downloading it to your own computer.

Why: a leak can't be taken back. Forks and clones keep every file forever, and with no admin nobody can remove anything from history. Keeping data on your own computer is safer for you too, and the source stays the copy of record. The checks refuse data files, per-person tables and binaries, and no label or vote can turn that off.

## How people take part

Everyone can help, and no help is too small. You need a free GitHub account for everything but sharing an idea. An AI agent can do any of these steps for you: tell it to "read AGENTS.md" and what you want.

1. **Share an idea.** Type one research question into the box on the [website](https://sci-commons.github.io/sci-commons/), with no account, or use the GitHub idea form. It joins the list as a numbered question (`priorities/P-NNNN.md`), with no name on it.
2. **Vote on ideas.** Open a question's issue and press 👍. Votes order the list.
3. **Join a question.** Each question that heads toward a paper gets a GitHub Discussion (Discussions tab, category Manuscripts, titled with the question's number). Say there what you'd like to do. To sign on to its manuscript, add the file `manuscripts/P-NNNN-<name>/people/<your-github-name>.md` with your name (and email, if you like) in a pull request.
4. **Do research.** Fork the repository, work in `projects/<your-github-name>/`, and open a pull request. Pre-register first if you will test a hypothesis. You can also run someone else's pre-registration in your own folder just to add compute, and say whose plan it follows.
5. **Write the manuscript.** Each question's manuscript is one living file, `manuscripts/P-NNNN-<name>/manuscript.md`, written one sentence per line so two people rarely touch the same line. The website shows it as a living draft, rebuilt on every merge. Edit it by pull request, and say in the description whether your text is AI-written, human-written or mixed (`Written by: AI`, `Written by: human` or `Written by: mixed`); nothing checks it, it's on trust. Small edits merge on their own; rewriting a section or changing the conclusions needs two approvals from people signed on and 72 hours. A group with a different take can start a second manuscript for the same question. If someone else's edit lands first, GitHub marks your pull request as conflicting: fix it in its "Resolve conflicts" editor in the browser. Disagreements over wording belong on the manuscript's discussion board, and a contested change to the conclusions goes to a vote.
6. **Review or check the numbers.** Use the review link on any manuscript's web page: write your review, or attach a DOCX or PDF with comments. Reviews are suggestions, crowd-sourced opinions: nobody has to act on them, and they never block an edit, a merge or a version. Yours is filed under your name and email, both public, and a substantial review or check of the numbers counts toward authorship.
7. **Add a dataset.** Add a dated note, `datasets/<name>/<YYYY-MM-DD>.md`, with a link, its terms quoted and how to download it. Notes are never edited: when terms change, add a newer note.
8. **Vote and hold.** Approve a pull request with a GitHub review, or comment `/hold` to stop a merge until a vote clears it (`/unhold` lifts your own hold). Your approvals count once your account is 180 days old and you have had a contribution merged at least 14 days ago.
9. **Release a version.** When a manuscript is ready, anyone signed on opens a pull request that adds only `versions/vN.md`. It needs approvals from a majority of the people signed on, seven days and no open `/hold`. Each version is frozen on the website at its own address, with what changed since the version before.
10. **Build any past state.** Comment `/build P-NNNN-<name> <commit, tag or date>` on any issue, and the action replies with a download of that state's HTML, DOCX and PDF.

[`AGENTS.md`](AGENTS.md) says where each kind of file goes, and [`GOVERNANCE.md`](GOVERNANCE.md) how votes work. The owner's one-time setup is in [`.github/SETUP.md`](.github/SETUP.md).

## What the checks do

Every pull request runs the same checks, taken from `main` so a pull request can't change the rules it is judged by:

- **Folders:** your own work stays in `projects/<your-github-name>/`. Shared files need the `infra` label, which a passed contributor vote adds.
- **Data:** data files, per-person tables and binaries are refused everywhere (pictures only in `docs/assets/` and a manuscript's `figures/`), and so is a line that names a `restricted` dataset next to a number. No label or vote turns this off. Dataset notes are only ever added, never edited.
- **Secrets:** keys, tokens and credential files are refused.
- **Pre-registrations:** a `PREREGISTRATION.md` goes in before the work in its folder and is locked on merge; changes go in a dated amendment.
- **Manuscripts:** [`manuscripts/P-NNNN-<name>/`](manuscripts/README.md) belongs to its question. `manuscript.md` takes one sentence per line; reviews, notes, versions and sign-ons are only added; `human/` folders hold only text people wrote; an edit to the text says who wrote it; a new manuscript links its question's discussion.
- **Votes:** the Contributor vote status shows what a pull request still needs ([`GOVERNANCE.md`](GOVERNANCE.md)).
- **Generated files:** the lists below, `PRIORITIES.md`, `status/` and `docs/` data are written by the Actions.

The checks don't certify that anything here is correct, original or reviewed.

<!-- MANUSCRIPTS LIST START -->
## Manuscripts

Built from [`manuscripts/`](manuscripts/README.md) by the Manuscripts action. Each opens on its living draft, which links to every frozen version, DOCX and PDF, its discussion and the review form.

### Pending human review

- [TEST: a trial run of the manuscript flow](https://sci-commons.github.io/public-test/manuscripts/P-0001-test-run/) (P-0001 · AI-written · no version yet · [discussion](https://github.com/sci-commons/public-test/discussions/12))

<!-- MANUSCRIPTS LIST END -->

<!-- PRIORITIES LIST START -->
## Priorities

The shared work list: research questions, one line each. Anyone may help with any question; nobody owns a question or the work on it.

**Questions are ordered by votes. The Actions keep this list up to date.**

### Open questions

| # | ID | Question | Votes | Status |
|---|---|---|---|---|
| 1 | P-0001 | [Can harmonization cause false positives?](priorities/P-0001.md) | [1](https://github.com/sci-commons/public-test/issues/6) |  |
| 2 | P-0002 | [Does older age pregnancy affect long term cognition](priorities/P-0002.md) | [0](https://github.com/sci-commons/public-test/issues/7) | mmx76: started ([P-0002-late-birth-maternal-cognition](projects/mmx76/P-0002-late-birth-maternal-cognition)) |

### How the priorities list works

1. **Ask a question:** use the idea box on the project's website (no account needed; your question goes on the list without your name), or open a pull request that adds one file, `priorities/new-<anything>.md`, holding your question on one line. AI assistance is fine; add only one question per pull request. An Action numbers it when it merges. Questions are append-only.
2. **Vote:** press 👍 on the question's issue, one vote per GitHub account. Votes set the order.
3. **Status:** comment on the question's issue to show where your account stands: `/claim` (working), `/park` or `/done`; `/release` takes you off. It shows as `account: status`, so others can join rather than duplicate. Working shows as stale after 3 days unless you comment `/claim` again. Nothing is reserved: anyone may work on any question.
4. **Work:** in your own folder, `projects/<your-github-name>/`. Start a subfolder's name with the question's ID (for example `projects/ada/P-0007-scanner-share/`) and it is linked beside your status. One account may keep several folders, each with its own pre-registration, for the same question.
5. **Order:** votes, then oldest first. A question whose issue is closed (answered or dropped) moves to the closed list.
<!-- PRIORITIES LIST END -->
