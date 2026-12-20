# Question box relay

## What it is and why it's needed

The website's question box lets anyone suggest a research question without a GitHub account. But only a GitHub account can open an issue, and the website is a set of plain files on GitHub Pages that can't hold a password or token safely: anyone could read it.

So the box sends each question to this relay, a few lines of code (`worker.js`) that run on Cloudflare's servers, not on GitHub. The relay holds a GitHub token as a secret. When a question arrives, it checks it lightly and opens an issue labelled `idea` with that token. The Maintain action then runs its own spam check, adds the question to the list with no name, and closes the issue.

The relay passes on only the question: not the sender's IP address, browser or anything else. Cloudflare's own request logs are off (`[observability]` in `wrangler.toml`).

Until the relay is set up, or if it ever stops working, the website's question box sends people to the GitHub question form instead, which needs an account.

**Cost:** Cloudflare's free plan allows 100,000 requests a day and needs no card.

## What you need

- The GitHub account that will own the token. Issues from the box show as opened by this account, so use the `sci-commons` account (or a separate bot account with Write access to the repository).
- A free Cloudflare account.
- For the command-line route only: Node.js, which brings `npm` and `npx`. On a Mac, either download the **LTS** installer from `https://nodejs.org` and run it, or, if you use Homebrew, run `brew install node`. Check it worked with `node --version` in a new terminal window. You also need a copy of this repository (`git clone`), to run commands in this folder.

There are two ways to put the relay on Cloudflare. Steps 1 to 3 are the same for both; then follow **4a** (the Cloudflare website, nothing to install) or **4b** (the command line, needs Node.js).

## Setup, step by step

### 1. Check `wrangler.toml`

Open `relay/idea-box/wrangler.toml` and check the two settings under `[vars]`:

- `REPO`: the repository the issues go to, as `owner/name`, for example `sci-commons/public-test`.
- `ALLOWED_ORIGIN`: the website's address with no path and no slash at the end, for example `https://sci-commons.github.io`. The relay refuses questions sent from anywhere else.

### 2. Make the GitHub token

Signed in to GitHub as the account from "What you need":

1. Open **Settings > Developer settings > Personal access tokens > Fine-grained tokens**, and press **Generate new token**.
2. **Token name:** `idea-box`. **Expiration:** **No expiration**. Once the owner account is locked nobody can make a new token, so an expiring token would turn the box off for good.
3. **Resource owner:** `sci-commons`. **Repository access:** **Only select repositories**, and pick the one repository from `REPO`.
4. **Permissions > Repository permissions > Issues:** **Read and write**. Leave every other permission as it is ("Metadata: Read-only" is added by itself and is fine).
5. Press **Generate token** and copy it. GitHub shows it only once; keep it somewhere safe until step 4.

This token can open and label issues in that one repository and do nothing else: it can't change code, settings or anything in other repositories.

### 3. Make the Cloudflare account

Sign up at `https://dash.cloudflare.com/sign-up` and confirm your email address. You don't need to add a website or a domain.

### 4a. Put the relay on Cloudflare, in the Cloudflare website

1. In the Cloudflare dashboard, open **Workers & Pages** (left menu, sometimes under **Compute**) and press **Create**, then **Create Worker** (the "Hello World" starter).
2. Name it `sci-commons-idea-box` and press **Deploy**. Cloudflare shows its address, like `https://sci-commons-idea-box.<your-subdomain>.workers.dev`; the first time it asks you to pick the subdomain. Copy the address.
3. Press **Edit code**. Delete everything in the editor, paste the whole of `worker.js` from this folder, and press **Deploy**.
4. Go back to the Worker and open **Settings > Variables and Secrets**. Press **Add** three times:
   - Type **Text**, name `REPO`, value the same as `REPO` in `wrangler.toml` (for example `sci-commons/public-test`).
   - Type **Text**, name `ALLOWED_ORIGIN`, value the same as `ALLOWED_ORIGIN` in `wrangler.toml` (for example `https://sci-commons.github.io`).
   - Type **Secret**, name `GITHUB_TOKEN`, value the token from step 2.
   Then press **Deploy**. The token is stored encrypted and never shown again.
5. Under **Settings > Observability**, leave **Workers Logs** off, so no request is recorded.

Then go on to step 5.

### 4b. Put the relay on Cloudflare, from the command line

In a terminal, in this folder (`relay/idea-box/`), run these one at a time:

```bash
npx wrangler login
```

A browser page opens and asks you to allow Wrangler (Cloudflare's command-line tool) to use your account. Press **Allow**, then come back to the terminal. The first `npx` run asks to install Wrangler; answer yes.

```bash
npx wrangler deploy
```

This uploads `worker.js`. The first time, it asks you to choose a `workers.dev` subdomain; any name works. At the end it prints the relay's address, like `https://sci-commons-idea-box.<your-subdomain>.workers.dev`. Copy it.

```bash
npx wrangler secret put GITHUB_TOKEN
```

Paste the token from step 2 when it asks, and press Enter. Nothing shows as you paste; that's normal. The token is now stored on Cloudflare, encrypted, and never appears in the repository.

### 5. Test the relay

```bash
curl -X POST "https://sci-commons-idea-box.<your-subdomain>.workers.dev" \
  -H "Origin: https://sci-commons.github.io" -H "Content-Type: application/json" \
  -d '{"question": "Does the question box relay open an issue on GitHub?"}'
```

Use your relay's address and your `ALLOWED_ORIGIN`. (`curl` is already on a Mac; in the Terminal app, paste all three lines at once.) You should get back `{"message":"Thanks! ..."}`, and a new issue labelled `idea` should appear in the repository within seconds. The Maintain action then turns it into a question on the list, so a test idea becomes a real question. On public-test that doesn't matter; on the real repository, send a question you'd want listed anyway.

### 6. Connect the website

In `docs/config.json`, set `"idea_relay_url"` to the relay's address, in a pull request. Once it's merged and the website has rebuilt (a minute or two), the question box on the website sends questions through the relay. Try one from the website to finish.

## If something goes wrong

- **"Send the question from the website" (403):** `ALLOWED_ORIGIN` doesn't match the website's address exactly. Fix it in **Settings > Variables and Secrets** (route 4a), or in `wrangler.toml` followed by `npx wrangler deploy` (route 4b).
- **"The question box is having trouble" (502):** GitHub refused the token: it's missing, mistyped, expired, or lacks Issues: Read and write on that repository. Replace `GITHUB_TOKEN` with a correct token, in **Settings > Variables and Secrets** or with `npx wrangler secret put GITHUB_TOKEN`.
- **To see what's happening:** open the Worker's **Logs** tab and press **Begin log stream** (or run `npx wrangler tail`), then send a question; each request shows up.
- **To turn the box off:** delete the token on GitHub, or delete the Worker (Settings > Delete, or `npx wrangler delete`). Then set `idea_relay_url` back to `""`, and the website uses the GitHub form again.

## What the relay refuses

Fewer than four words, more than 300 characters, more than one link, and anything a bot puts in a hidden field on the form. Anyone determined can still send questions through it, so the Maintain action's spam check, and closing spam issues, are the real filter.

## Tests

`node relay/idea-box/test.mjs` checks the relay's light check and the issue it writes.
