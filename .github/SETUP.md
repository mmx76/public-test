# One-time setup by the owner account

GitHub needs one owner account, and only it can change the settings below. Do them all once, before the owner's password is retired (see `GOVERNANCE.md`). After that, contributors run everything through pull requests and votes. Nothing here depends on the repository's name.

## 1. Actions

1. **Settings > Actions > General > Actions permissions:** allow all actions.
2. **Workflow permissions:** choose **Read and write permissions**, and save.
3. **Fork pull request workflows from outside collaborators:** choose **Require approval for first-time contributors who are new to GitHub**, the lowest option. Higher options hold every newcomer's checks until someone with write access approves them, and after the lock nobody can.
4. **Actions tab > Maintain > Run workflow** once. It creates the `infra`, `idea` and `review` labels, opens one issue per question for votes, and builds the lists.

## 2. The main branch rule

**Settings > Rules > Rulesets > New branch ruleset**, target the default branch:

- **Require a pull request before merging**, with 0 required approvals (the vote counter counts approvals itself).
- **Require status checks to pass:** `Folders, questions, pre-registrations, data and secrets`, `Tool tests` and `Contributor vote`.
- **Block force pushes** and **Restrict deletions**.
- **Bypass list:** add **GitHub Actions** only (Add bypass > Apps), so the Actions can commit the generated lists and merge passed votes. Add no person or team.

## 3. Issues, Discussions and Pages

- **Settings > General > Features:** tick **Issues** and **Discussions**. The Maintain action opens one discussion per question and per manuscript.
- **Discussions tab > the pencil beside Categories:** add two categories, **Questions** and **Manuscripts** (format: Open-ended discussion). Without them, discussions go in **General**.
- **Settings > Pages:** Source **Deploy from a branch**, branch `main`, folder `/docs`. The site appears at `https://<owner>.github.io/<repo>/` and finds its own repository from that address.

## 4. Question box (no account needed)

The website's question box lets people suggest a question without a GitHub account. It sends questions to a small relay on Cloudflare, which opens an `idea` issue with a token only the owner can make. [`relay/idea-box/README.md`](../relay/idea-box/README.md) walks through it step by step: the token (Issues: Read and write on this repository only, with no expiry), a free Cloudflare account, three commands, a test, and the line in `docs/config.json`. Until it's set up, the question box links to the GitHub idea form instead.

Do this before the lock: afterwards nobody can make a new token.

## 5. What runs by itself

| Action | When | What it does |
|---|---|---|
| Checks | every pull request | folders, questions, pre-registrations, data, secrets, manuscripts, tool tests |
| Automerge | after the checks, on reviews and comments, every 30 minutes | counts votes, sets the `Contributor vote` status, merges what passed |
| Maintain | idea or review issues, every hour | files new questions and reviews into `reviews/human/`, rebuilds lists |
| Manuscripts | merges to manuscripts, every 3 hours | rebuilds each living draft, freezes each new version once |
| Build request | a `/build <folder> <date, tag or commit>` comment | builds that past state as a download, three per person per hour |

Reviews are suggestions. A review needs the reviewer's name and email, both public, and a review never blocks a merge, an edit or a version.
