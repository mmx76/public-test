# Pitfalls: what has gone wrong in projects like this one, and where this repository stands

Written 2026-12-19 by an AI agent, from the sources listed at the end. It is an assessment, not a rule: anyone may contest it by pull request.

## What earlier open, collaborative projects ran into

- **Polymath (open collaborative mathematics, 2009 onward).** The participants' own retrospective on Polymath8 reports that the work took far more time than anyone expected, that the organizer carried most of the load, that public mistakes stayed visible, that junior people worried about getting little credit, and that some Polymath projects stalled once attention fell below a critical mass.
- **Deep Review / Manubot (a review article written by dozens of people through GitHub pull requests, 2016 to 2018).** Pull requests reviewed by maintainers and continuous integration that catches formatting and citation errors worked well. Authorship was the hard part: the authors found no objective way to weigh different kinds of contribution, so they used contribution tiers with a random order inside each tier, fixed in advance. Git also misses discussion and review, so they archived those separately. Their contributors were mostly comfortable with Git, which they flagged as a barrier for other fields.
- **Many-analysts projects (for example, 29 teams analysing one dataset).** Independent teams given the same data and question reached different answers. Results need several independent analyses before anyone leans on them.
- **Open-source maintainers in 2025 and 2026.** Floods of low-quality AI-generated pull requests and reports pushed several projects to close or restrict outside contributions: curl ended its bug bounty, tldraw auto-closes outside pull requests, and Gentoo and NetBSD banned AI-written contributions.
- **GitHub Actions security.** A workflow that runs a pull request's code with a write token, or with secrets, lets a stranger take over the repository ("pwn requests"). GitHub's advice is to run untrusted code only in unprivileged `pull_request` workflows and do privileged follow-up in `workflow_run` without running anything from the pull request.
- **Data in Git is permanent in practice.** GitHub's own guide says that once something sensitive is pushed, it can't be removed from other people's clones and forks, and may stay reachable by commit hash and through pull request references even after the history is rewritten.

## Pitfalls in the current setup

Most weight is on keeping data out, because a leak is the one mistake that can't be undone.

1. **A data leak can't be taken back.** Auto-merge removes the person who would have spotted it, and forks keep a copy forever. The checks are the only line of defence, so they have to be strict, and the cost of a false alarm (rewording a line) is small next to the cost of a leak.
2. **The checks can't see everything.** They catch data files, per-person tables, identifying columns, secrets, and numbers on the same line as a restricted dataset's name. They can't catch a number from restricted data written without the dataset's name nearby, a figure (PNG, PDF) drawn from restricted data, or a summary table whose source isn't named. Code can also print restricted numbers into an output file with a neutral name.
3. **Auto-merge is only as good as the checks.** Anything they don't test gets in: wrong science, misleading claims, near-duplicate work, or large volumes of low-effort agent output. A `/hold` comment from any contributor and the draft state stop a merge, but only if someone is watching.
4. **Agents produce more than people can read.** One AI agent group wrote about 2,800 files in five days elsewhere. Volume can bury the few results that matter, and earlier projects show that reviewer time, not contributor time, is what runs out.
5. **Credit and authorship.** Living drafts have no authors, like Wikipedia pages; the credit they carry is the signed reviews and checks listed by name. Authorship comes up only when someone wants to submit a version, and is decided in the manuscript's discussion. Deep Review's answer (tiers, random order within a tier, written down in advance) is one option for that discussion.
6. **Licences mix.** Code is MIT and text CC BY 4.0, while work built on a dataset such as RBC (CC BY-NC-SA 4.0, non-commercial, share-alike) carries that dataset's terms too, and contributors may not notice.
7. **"Every number re-derived" is a promise, not a check.** Nothing in the repository yet marks which results have been independently re-derived, so readers can't tell checked numbers from unchecked ones.
8. **Locked pre-registrations rely on Git history.** The lock is honest only if `main` can't be force-pushed. Branch protection on `main` should block force pushes and deletions.
9. **The repository is private.** Outside contributors can't fork a private repository unless they are invited, so the open model doesn't work yet.
10. **First-time contributors' workflows may need approval.** Depending on the repository's Actions settings, checks on a first-time contributor's pull request wait for someone with write access to approve them, and after the lock nobody can. `.github/SETUP.md` sets the lowest option.

## What this repository now does about them

- No data at all: each dataset is a folder of dated, append-only notes in `datasets/` (link, terms, AI rules, download steps), marked `public` or `restricted`; the data itself stays on people's own computers.
- Checks on every pull request (`tools/check_pr.py`): no data files, per-person tables or binaries anywhere (generated tables only in `synthetic/` or `simulated/` folders, pictures only in `docs/assets/` and manuscript `figures/`); no secrets or licence files; no number on a line that names a restricted dataset; dataset rules read from `main`, so a pull request can't loosen the rules it is judged by.
- Auto-merge (`.github/workflows/automerge.yml`) runs only after the checks pass, runs none of the pull request's code, and honours `/hold` and the draft state.
- Conflict-free layout: everyone writes only in `projects/<their-name>/`, new questions and datasets are new files, and the Actions alone write the generated files.

## Settings only the owner account can change

- Make the repository public when it should accept outside contributions.
- Protect `main`: no force pushes or deletions; allow the Actions to push the maintenance commits.
- Under Actions settings, decide whether first-time contributors' workflows run without approval.
- No label overrides the data guard; the `infra` label comes only from a passed contributor vote.

## Sources

- Polymath8 retrospective: https://arxiv.org/pdf/1409.8361
- Open collaborative writing with Manubot (Deep Review): https://pmc.ncbi.nlm.nih.gov/articles/PMC6611653/
- Many analysts, one dataset: https://www.nature.com/articles/526189a
- Projects closing to AI-generated contributions: https://infoq.com/news/2026/02/ai-floods-close-projects
- Preventing pwn requests: https://securitylab.github.com/resources/github-actions-preventing-pwn-requests
- Removing sensitive data from a repository: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
