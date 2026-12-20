# One-time setup by the owner account

GitHub needs one owner account, and only it can change the settings below. Do them all once, in order, before the owner's password is retired (see `GOVERNANCE.md`). After that, contributors run everything through pull requests and votes. Nothing here depends on the repository's name.

Use a web browser on a computer, signed in as the owner. The GitHub phone app can't change most of these settings; on a phone's browser, switch to the desktop site first.

## 1. Actions

1. Open the repository, then **Settings** (top bar) > **Actions** > **General** (left side).
2. **Actions permissions:** choose **Allow all actions and reusable workflows**.
3. **Workflow permissions:** choose **Read and write permissions**, then **Save**.
4. **Fork pull request workflows from outside collaborators:** choose **Require approval for first-time contributors who are new to GitHub**, the lowest option, then **Save**. Higher options hold every newcomer's checks until someone with write access approves them, and after the lock nobody can.

## 2. Issues, Discussions and Pages

1. **Settings > General**, scroll to **Features**: tick **Issues** and **Discussions**.
2. Open the **Discussions** tab (top bar). In the left side list, next to **Categories**, press the pencil icon.
3. Press **New category**. Name it **Questions**, keep the format **Open-ended discussion**, and press **Create**.
4. Do the same for **Manuscripts**. The Maintain action opens one discussion per question in Questions and one per manuscript in Manuscripts. Without these two categories, discussions go in **General**.
5. **Settings > Pages:** under **Build and deployment**, Source **Deploy from a branch**, branch `main`, folder `/docs`, then **Save**. The site appears at `https://<owner>.github.io/<repo>/` within a few minutes and finds its own repository from that address.

## 3. First runs

1. Open the **Actions** tab, choose **Maintain** on the left, press **Run workflow**, then **Run workflow** again. It creates the `question`, `infra`, `idea` and `review` labels, opens one issue per question for votes and one discussion per question and manuscript, and builds the lists.
2. When it finishes, do the same for **Manuscripts**. It builds each manuscript's pages.
3. Open the site and check that the questions, manuscripts and buttons show.

## 4. The main branch rule

Do this last, after the first runs, because it stops anyone, the owner included, from pushing to `main` directly.

**Settings > Rules > Rulesets > New ruleset > New branch ruleset**:

1. **Ruleset name:** `main`. **Enforcement status:** **Active**.
2. **Target branches:** **Add target > Include default branch**.
3. Tick **Require a pull request before merging**, with **Required approvals** 0 (the vote counter counts approvals itself).
4. Tick **Require status checks to pass**, and add `Folders, questions, pre-registrations, data and secrets`, `Tool tests` and `Contributor vote`.
5. Tick **Block force pushes**, and keep **Restrict deletions** ticked.
6. **Bypass list:** **Add bypass > GitHub Actions** only, so the Actions can commit the generated lists and merge passed votes. Add no person or team.
7. **Create**.

## 5. Question box (no account needed)

The website's question box lets people ask a question without a GitHub account. It sends questions to a small relay on Cloudflare, which opens an `idea` issue with a token only the owner can make. [`relay/idea-box/README.md`](../relay/idea-box/README.md) walks through it step by step: the token (Issues: Read and write on this repository only, with no expiry), a free Cloudflare account, pasting the code or three commands, a test, and the line in `docs/config.json`. Until it's set up, the question box links to the GitHub question form instead.

Whenever `relay/idea-box/worker.js` changes on `main`, the copy running on Cloudflare stays as it was until someone redeploys it: paste the new file into the Worker's editor and press **Deploy** (or run `npx wrangler deploy`). After the lock, this needs whoever holds the Cloudflare account, so keep that account's login with the recovery codes.

Do this before the lock: afterwards nobody can make a new GitHub token.

## 6. Optional: the short address

To send `https://<owner>.github.io` (with nothing after it) to the site, create a public repository named exactly `<owner>.github.io` holding an `index.html` and `404.html` that redirect to `https://<owner>.github.io/<repo>/`, and turn on Pages for it (branch `main`, folder `/ (root)`).

## 7. Before the lock

GitHub can reset the owner's password through the account's email, so the lock holds only if that email account and the recovery codes are retired too, or split among people who must agree to use them.

## What runs by itself

| Action | When | What it does |
|---|---|---|
| Checks | every pull request | folders, questions, pre-registrations, data, secrets, manuscripts, tool tests |
| Automerge | after the checks, on reviews and comments, every 30 minutes | counts votes, sets the `Contributor vote` status, merges what passed |
| Maintain | idea or review issues, every hour, after merges | files new questions and reviews, opens a discussion per question and manuscript, lists pull requests waiting for a vote, rebuilds lists, and starts Manuscripts when a review arrives |
| Manuscripts | merges to manuscripts, when Maintain files a review, every 3 hours | rebuilds each living draft with its buttons, freezes each new version once |
| Build request | a `/build <folder> <date, tag or commit>` comment | builds that past state as a download, three per person per hour |
| Manuscript watch | a merged change to a manuscript's text, a `/revert` comment on one | mentions everyone signed on; for someone signed on, pushes an `undo-N` branch and replies with a link that opens it as a pull request |

The buttons on each manuscript's page (Join this manuscript, Suggest an edit, Propose a version, Mark preprint or published) only open GitHub's own screens, filled in; they need no setup.

Reviews are suggestions. A review needs the reviewer's name and email, both public, and a review never blocks a merge, an edit or a version.
