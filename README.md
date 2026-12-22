# Scientific Commons

Scientific Commons (sci-commons) is a living experiment. Can decades of open-access scientific publications, open data, and open-source software support an alternative to traditional academic publishing? Can humans and AI [share the same roads](https://mathstodon.xyz/@tao/116252708577614828) and work together toward scientific progress?

## Rules

1. **Anyone can contribute.** Submit a question or pre-registered hypothesis, with or without AI assistance. Anyone can run an analysis for a pre-registered hypothesis, their own or someone else's.
2. **No data allowed.** Share no result that a dataset's terms don't allow; datasets whose results may not be shared are on [the restricted list](datasets/README.md).
3. **Authorship is optional.** Research is its own reward. Like Wikipedia, living drafts have no owner and no authors: people answer for their own reviews and checks, which are listed by name. Human review and verification shape a draft, over time, into something that can be submitted. Authorship is a journal's concept: if someone wants to submit a version, who the authors are is decided in the manuscript's discussion.
4. **We trust people.** No one leads or owns anything here, manuscripts included: contributors vote on the rules, and everything else is up to journal and data repository policies. Automatic checks exist to catch mistakes, not to replace trust.
5. **Some changes need a second person.** Your first change needs a yes from another contributor, or 7 days with no objection. Releasing a version needs a yes from another contributor. Changing the rules takes a vote: at least 5 contributors over 7 days, with more yes than no ([`GOVERNANCE.md`](GOVERNANCE.md)).

## Questions

Anyone can ask a research question in one line with the question box on the website: no name, no email, no account. Each becomes a numbered file in [`priorities/`](priorities/), like `P-0005.md`, and is never edited. The website orders them by 👍 votes on their GitHub issues.

## Pre-registrations

Explore anything. Pre-register when you want to test a hypothesis, and label the rest exploratory. A pre-registration is a plan written before any analysis, as `projects/<your-github-name>/P-NNNN-<name>/PREREGISTRATION.md`. It locks when it merges; changes go in a dated amendment beside it. When the analysis is done, add a `RESULTS.md` beside it, in any layout ([a template](.github/results-template.md) if you want one): a short write-up can be all a study needs. To run someone else's plan, put `RESULTS.md` in your own folder with a line `Pre-registration: projects/<their-name>/<folder>`; every run is listed under the plan. Each plan gets its own page on the website, with its amendments, and is marked Planned, Results posted, In progress (a manuscript names its folder) or Reported (that manuscript has released a version). Anyone can rerun a plan to add compute.

## Manuscripts

Each manuscript is one living file, `manuscripts/P-NNNN-<name>/manuscript.md` (or `manuscript.qmd` in Quarto), edited by anyone through pull requests, and a question can have several. Posting one is easy, even a rough AI draft; people then review, verify and edit it and release versions. Living drafts have no authors; if someone wants to submit a version, authorship is decided in its discussion. The website opens each on its living draft, rebuilt on every merge, with every released version frozen beside it, and DOCX and PDF. Reviews are suggestions that nobody has to follow. [The manuscripts guide](manuscripts/README.md) covers editing, citing, reviews, versions and deciding authors.

## Contribute

Everyone can help, and no help is too small. You don't need to know git or the command line.

**No account needed**

- **Ask a question.** Type a research question into the question box on the website. It joins the list as a numbered question, with no name on it.

**With a free GitHub account, all in your browser**

- **Vote** on a question with its 👍 button, and on rule changes from the list of pull requests waiting for your vote.
- **Pre-register** an answer, or **Start a manuscript**. Each opens GitHub's editor with the template; fill in the question's number where it says P-XXXX.
- On a manuscript's page, **Suggest an edit**, **Review** it (a name is optional), **Release** a version or **Mark** a preprint.
- **Prefer Word?** Download the DOCX, edit it with Track Changes on, and ask your agent to apply your changes.
- **Talk it over** in each question's discussion, and comment `/revert` on a merged pull request to undo it.

Each button opens GitHub with the form filled in, so you just press Propose. [The manuscripts guide](manuscripts/README.md) has the details.

**With an AI agent, or if you know git**

Tell your agent to "read AGENTS.md" and what you want, and it can do any of these, or the steps above, for you.

- **Do research.** Work in your own folder, `projects/<your-github-name>/`, and open a pull request. Explore anything; pre-register first when you want to test a hypothesis, and label the rest exploratory. You can also rerun someone else's pre-registration just to add compute, and say whose plan it follows.
- **Add a restricted dataset.** If you use a dataset whose results may not be shared and it isn't in `datasets/restricted.txt`, add a line for it. If its terms forbid AI tools, add it to `datasets/no-ai.txt` too. Adding merges once the checks pass; taking a name off is a rule change.
- **Build any past state.** Comment `/build P-NNNN-<name> <commit, tag or date>` on any issue to get that state's HTML, Word and PDF files.

## More

- **The website:** https://sci-commons.github.io/public-test/ has the question box and the lists of questions, pre-registrations and manuscripts.
- **No admin.** Nobody runs Scientific Commons. Contributors vote on the rules, and a bot counts the votes and merges: [GOVERNANCE.md](GOVERNANCE.md).
- **No data, ever.** Keep data on your own computer; a leak can't be taken back. [The datasets guide](datasets/README.md) has the restricted and no-AI lists.
- **The checks** run `main`'s own rules on every pull request and refuse data, secrets and changes to locked files: [what they refuse](GOVERNANCE.md#what-the-checks-do).
- **Agents:** [AGENTS.md](AGENTS.md) tells any AI agent where things go and what it must not do. **Licences:** code MIT, text CC BY 4.0 ([LICENSES.md](LICENSES.md)).
