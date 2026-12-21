# Governance

We trust people. Most changes merge as soon as the checks pass, the checks only catch mistakes, and anyone can undo a merged change. No person or account leads, owns or can override the work. The `tools/governance.py` action reads every open pull request, shows what it still needs as a **Contributor vote** status and in one friendly note it keeps up to date, and merges it once that and the checks are done.

## Who's who

- **Contributor:** any GitHub account with at least one change merged into `main`. The repository owner's account and bots never vote.
- **Manuscripts have no owner and no authors.** Anyone edits them; nobody leads one or decides for it.

A vote is a pull request review: **Approve** on the latest commit is a yes (a new push asks again), and **Request changes** is a no or an objection. Your own review on your own pull request doesn't count.

## The rules

1. **Everything else merges once the checks pass.** Your own work, other people's folders, questions, reviews, notes, the website's pages and any edit to a manuscript's text.
2. **One yes.** Your very first change to the repository needs a yes from one contributor other than you, or 7 days with no objection. That's the only guard on posting; a new manuscript needs nothing more.
3. **A release needs a second person.** Releasing a version (`versions/vN.md`) or recording a preprint or publication (`status/`) needs a yes from one contributor other than you. There is no timeout, so nobody releases alone.
4. **Rule changes take a vote.** Changes to `.github/` (workflows, templates, settings notes), `tools/` (the checks, the vote counter and the other actions), `relay/`, this file, `README.md`, `AGENTS.md`, the licences, `datasets/README.md`, and taking a name off either dataset list, `datasets/restricted.txt` or `datasets/no-ai.txt` (adding one merges once the checks pass). Contributors vote for 7 days, and the change passes with at least 5 votes and more yes than no. A passed vote adds the `infra` label, so the checks allow the files.
5. **Anyone can undo.** Comment `/revert` on any merged pull request. A branch that undoes it appears, with a link that opens the undo as a pull request, and it goes through these same rules.

## Authorship

Authorship is optional; research is its own reward. Living drafts have no owner and no authors, and most start as a rough AI draft. People review it, check its numbers and edit it, and release versions as it improves; the signed reviews and checks listed on its page are the credit a draft carries. When someone wants to submit a version as a preprint or to a journal, who the authors are is decided in the manuscript's discussion, among the people who did the work ([Deciding authors](manuscripts/README.md#deciding-authors)). No vote, review or rule here makes anyone an author. An AI is not a person, so an agent is never an author.

## What no vote can change

- The data guard. The repository never holds data: the checks refuse data files, per-person tables, binaries and numbers next to a restricted dataset's name whatever the labels, so no vote can let data in.
- The secrets check, and the checks running `main`'s own copy of the rules, so a pull request can't change the rules it is judged by.
- A pull request that takes a name off a dataset list is still checked against it, so nothing can slip in while the name comes off.
- The no-AI guard: an AI-written pull request may not add code that names a dataset on `datasets/no-ai.txt`, whatever the labels.
- Anyone's own data terms and licences (`LICENSES.md`).

## What the checks do

Every pull request runs the same checks, taken from `main` so a pull request can't change the rules it is judged by:

- **Rule files:** `.github/`, `tools/`, `relay/`, `README.md`, `GOVERNANCE.md`, `AGENTS.md`, the licences and `datasets/README.md` need the `infra` label, which a passed rules vote adds. Your own work goes in `projects/<your-github-name>/`.
- **Data:** data files, per-person tables and binaries are refused everywhere (pictures only in `docs/assets/` and a manuscript's `figures/`), and so is a line that names a dataset on the restricted list next to a number. No label or vote turns this off.
- **No-AI datasets:** a pull request written by AI (it says "Written by: AI" or "mixed", or its commits are marked as made with an AI tool) may not add code that names a dataset on `datasets/no-ai.txt`, whose terms forbid AI tools.
- **Secrets:** keys, tokens and credential files are refused.
- **Pre-registrations:** a `PREREGISTRATION.md` goes in before the work in its folder and is locked on merge; changes go in a dated amendment.
- **Manuscripts:** [`manuscripts/P-NNNN-<name>/`](manuscripts/README.md) belongs to its question. Its text, `manuscript.md` or `manuscript.qmd`, takes one sentence per line and every `[@key]` it cites is in its `references.bib`; reviews, notes and versions are only added.
- **Votes:** the Contributor vote status shows what a pull request still needs.
- **Generated files:** `PRIORITIES.md`, `status/` and `docs/` data are written by the Actions.

The checks don't certify that anything here is correct, original or reviewed.

## The owner account

GitHub requires one owner account. It never votes and never merges. It acts only to take down content that breaks a dataset's terms or the law, to recover from a compromised account, or to apply a settings change that contributors voted for in a pull request. If its password is retired, none of these can happen, so every rule above has to hold on its own.

## Known limits

- Until 5 contributors other than the author vote, no rule change can pass.
- Any account with one merged change can vote, so several accounts run by one person could carry a rules vote. The 7-day window gives everyone time to vote no, and anyone can `/revert`.
- A release waits as long as nobody else says yes; anyone can also copy the draft into a new manuscript and carry on.
- GitHub may ask someone with write access to approve the checks of a first-time contributor's pull request. The fork setting in `.github/SETUP.md` keeps that to brand-new GitHub accounts.
