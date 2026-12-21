import assert from "node:assert/strict";
import worker, { check, issueBody } from "./worker.js";

assert.deepEqual(check("   "), [null, "Please write your question first."]);
assert.equal(check("x".repeat(301))[0], null);
assert.equal(check("see http://a and http://b now")[0], "see http://a and http://b now");
assert.equal(check("Does sleep   change cortical thickness?")[0], "Does sleep change cortical thickness?");
assert.match(issueBody("Q here?"), /^### Question\n\nQ here\?\n/);

const env = { REPO: "o/r", ALLOWED_ORIGIN: "https://o.github.io", GITHUB_TOKEN: "t" };
const post = (body, origin = "https://o.github.io") => new Request("https://relay/", {
  method: "POST", headers: { Origin: origin, "Content-Type": "application/json" }, body: JSON.stringify(body) });
let sent = null;
globalThis.fetch = async (url, init) => { sent = { url, init }; return new Response("{}", { status: 201 }); };

assert.equal((await worker.fetch(post({ question: "Does sleep change cortical thickness?" }), env)).status, 200);
const issue = JSON.parse(sent.init.body);
assert.equal(sent.url, "https://api.github.com/repos/o/r/issues");
assert.deepEqual(issue.labels, ["idea"]);
assert.equal(Object.keys(issue).sort().join(), "body,labels,title");
sent = null;
assert.equal((await worker.fetch(post({ question: "x y z w", website: "spam" }), env)).status, 200);
assert.equal(sent, null);
assert.equal((await worker.fetch(post({ question: "Does sleep change things?" }, "https://evil.example"), env)).status, 403);
assert.equal((await worker.fetch(post({ question: "" }), env)).status, 400);
// The browser's preflight before every post: an empty 204 that allows the website.
const pre = await worker.fetch(new Request("https://relay/", { method: "OPTIONS", headers: { Origin: "https://o.github.io" } }), env);
assert.equal(pre.status, 204);
assert.equal(await pre.text(), "");
assert.equal(pre.headers.get("Access-Control-Allow-Origin"), "https://o.github.io");
assert.match(pre.headers.get("Access-Control-Allow-Methods"), /POST/);
console.log("relay tests passed");
