// Question box relay: lets anyone ask a question on the website without a GitHub account.
//
// The website posts {question, website} here. This Worker checks it lightly and
// opens an issue labelled "idea" with a bot account's token, in the same format
// as .github/ISSUE_TEMPLATE/idea.yml. The Maintain action then runs the full
// light check, adds the question to the list with no name and closes the issue.
//
// Nothing about the sender is stored or forwarded: not their IP address, browser
// or anything else. The issue holds only the question. Cloudflare's own logs are
// off unless you turn them on (see wrangler.toml).
//
// Settings (wrangler.toml and `wrangler secret put`):
//   GITHUB_TOKEN    secret: a fine-grained token with Issues read and write on this repository only
//   REPO            owner/name, e.g. sci-commons/sci-commons
//   ALLOWED_ORIGIN  the website's origin, e.g. https://sci-commons.github.io

const MAX_CHARS = 300;

export function check(question) {
  const q = String(question || "").replace(/\s+/g, " ").trim();
  if (q.split(" ").length < 4) return [null, "Please write at least four words."];
  if (q.length > MAX_CHARS) return [null, `Please keep it to ${MAX_CHARS} characters.`];
  if ((q.match(/https?:\/\//g) || []).length > 1) return [null, "Please include at most one link."];
  return [q, ""];
}

export function issueBody(q) {
  return `### Question\n\n${q}\n\n<!-- Shared through the website's question box, without a GitHub account. -->\n`;
}

function reply(status, message, origin) {
  // A 204 (the browser's preflight) must have no body, or Cloudflare refuses to send it.
  const empty = status === 204;
  return new Response(empty ? null : JSON.stringify({ message }), {
    status,
    headers: {
      ...(empty ? {} : { "Content-Type": "application/json" }),
      "Access-Control-Allow-Origin": origin,
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    },
  });
}

export default {
  async fetch(request, env) {
    const origin = env.ALLOWED_ORIGIN || "";
    if (request.method === "OPTIONS") return reply(204, "", origin);
    if (request.method !== "POST") return reply(405, "Send the question from the website.", origin);
    if (origin && request.headers.get("Origin") !== origin) return reply(403, "Send the question from the website.", origin);
    if ((request.headers.get("Content-Length") || 0) > 4000) return reply(413, "That's too long.", origin);
    let data;
    try { data = await request.json(); } catch { return reply(400, "Something went wrong; please try again.", origin); }
    if (data.website) return reply(200, "Thanks!", origin);  // a hidden field only bots fill in
    const [q, problem] = check(data.question);
    if (!q) return reply(400, problem, origin);
    const r = await fetch(`https://api.github.com/repos/${env.REPO}/issues`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.GITHUB_TOKEN}`,
        Accept: "application/vnd.github+json",
        "User-Agent": "sci-commons-idea-box",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ title: "Question", body: issueBody(q), labels: ["idea"] }),
    });
    if (!r.ok) return reply(502, "The question box is having trouble; please try again later.", origin);
    return reply(200, "Thanks! Your question joins the list within an hour if it passes the spam check.", origin);
  },
};
