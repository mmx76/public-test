# One-time setup by the owner account

GitHub needs one owner account, and only it can change the settings below. Do them all once, before the owner's password is retired (see `GOVERNANCE.md`). After that, contributors run everything through pull requests and votes. Nothing here depends on the repository's name.

## 1. Actions

1. **Settings > Actions > General > Actions permissions:** allow all actions.
2. **Workflow permissions:** choose **Read and write permissions**, and save.
3. **Fork pull request workflows from outside collaborators:** choose **Require approval for first-time contributors who are new to GitHub**, the lowest option. Higher options hold every newcomer's checks until someone with write access approves them, and after the lock nobody can.
4. **Actions tab > Maintain > Run workflow** once. It creates the `infra`, `data-reviewed`, `idea` and `review` labels, opens one issue per question for votes, and builds the lists.

## 2. The main branch rule

**Settings > Rules > Rulesets > New branch ruleset**, target the default branch:

- **Require a pull request before merging**, with 0 required approvals (the vote counter counts approvals itself).
- **Require status checks to pass:** `Folders, questions, pre-registrations, data and secrets`, `Tool tests` and `Contributor vote`.
- **Block force pushes** and **Restrict deletions**.
- **Bypass list:** add **GitHub Actions** only (Add bypass > Apps), so the Actions can commit the generated lists and merge passed votes. Add no person or team.

## 3. Issues, Discussions and Pages

- **Settings > General > Features:** tick **Issues** and **Discussions**. People open a discussion for a question before its manuscript exists, to sign on; the manuscript's `README.md` links to it.
- **Settings > Pages:** Source **Deploy from a branch**, branch `main`, folder `/docs`. The site appears at `https://<owner>.github.io/<repo>/` and finds its own repository from that address.

## 4. Idea box (no account needed)

The website's idea box posts to a small Cloudflare Worker in [`relay/idea-box/`](../relay/idea-box/README.md), which opens an `idea` issue. Until it's set up, the website links to the GitHub idea form instead.

1. **A token.** From the owner account, or better a separate bot account with Write access, create a fine-grained token for this repository only, with **Issues: Read and write** and nothing else, and **no expiry date**. A token that expires after the lock can't be replaced, and the box falls back to the GitHub form.
2. **The Worker.** With a free Cloudflare account and Node, in `relay/idea-box/`: set `ALLOWED_ORIGIN` and `REPO` in `wrangler.toml`, then `npx wrangler login`, `npx wrangler secret put GITHUB_TOKEN` (paste the token), `npx wrangler deploy`.
3. **The website.** Put the Worker's address in `docs/config.json` as `idea_relay_url`, in the last owner commit.

The Worker accepts posts only from the website, refuses fewer than four words, more than 300 characters or more than one link, and ignores bots that fill a hidden field. The Maintain action's light check and closing spam issues are the real filter.

## 5. What runs by itself

| Action | When | What it does |
|---|---|---|
| Checks | every pull request | folders, questions, pre-registrations, data, secrets, manuscripts, tool tests |
| Automerge | after the checks, on reviews and comments, every 30 minutes | counts votes, sets the `Contributor vote` status, merges what passed |
| Maintain | idea or review issues, every 3 hours | files ideas as questions and reviews into `reviews/human/`, rebuilds lists |
| Manuscripts | merges to manuscripts, every 3 hours | rebuilds each living draft, freezes each new version once |
| Build request | a `/build <folder> <date, tag or commit>` comment | builds that past state as a download, three per person per hour |
| Claim, Contributions | merges | numbers new questions, logs contributions per project |

Reviews are suggestions. Reviewer email is optional, and a review never blocks a merge, an edit or a version.
