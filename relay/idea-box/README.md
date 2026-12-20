# Idea box relay

The website's idea box needs no GitHub account. Its text box posts to this small Cloudflare Worker, which opens an issue labelled `idea` with a bot account's token. The Maintain action then checks the question, adds it to the list with no name and closes the issue. The Worker passes on only the question: no IP address or other detail of the sender.

Setup is in [`.github/SETUP.md`](../../.github/SETUP.md), section 3. Without it, the website's idea box falls back to the GitHub form.

`test.mjs` checks the Worker's light check and the issue format: `node relay/idea-box/test.mjs`.
