import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import manuscript_watch as w  # noqa: E402


class Api:
    repo = "sci-commons/sci-commons"

    def __init__(self, merged=True, files=("manuscripts/P-0007-x/manuscript.md",), people=("bo", "cy"),
                 comments=(), merge_sha=""):
        self.pr = {"merged_at": "2026-12-20T00:00:00Z" if merged else None, "user": {"login": "ada"},
                   "merge_commit_sha": merge_sha}
        self.files = [{"filename": f, "status": "modified"} for f in files]
        self.people, self.comments, self.calls = list(people), list(comments), []

    def get(self, path):
        if path.endswith("/pulls/5"):
            return self.pr
        if "/people?ref=main" in path:
            return [{"name": f"{p}.md"} for p in self.people]
        raise KeyError(path)

    def pages(self, path):
        return self.files if path.endswith("/files") else self.comments

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        return {}


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


class WatchTests(unittest.TestCase):
    def test_notice_mentions_everyone_signed_on_but_the_author(self):
        api = Api(people=("ada", "bo", "cy"))
        text = w.notify(api, 5)
        self.assertIn("@bo @cy", text)
        self.assertNotIn("@ada", text)
        self.assertIn("/revert", text)
        self.assertEqual(len(api.calls), 1)

    def test_notice_is_posted_once_and_only_for_manuscript_text(self):
        self.assertEqual(w.notify(Api(comments=[{"body": w.MARKER + " earlier"}]), 5), "")
        self.assertEqual(w.notify(Api(files=("manuscripts/P-0007-x/people/bo.md",)), 5), "")
        self.assertEqual(w.notify(Api(merged=False), 5), "")
        self.assertEqual(w.notify(Api(people=("ada",)), 5), "")

    def test_only_people_signed_on_can_revert_a_merged_change(self):
        reply = w.revert(Api(), 5, "stranger")
        self.assertIn("only people signed on", reply)
        self.assertIn("after it has merged", w.revert(Api(merged=False), 5, "bo"))
        self.assertIn("made none", w.revert(Api(files=("README.md",)), 5, "bo"))

    def test_revert_pushes_an_undo_branch_and_links_the_pull_request(self):
        with tempfile.TemporaryDirectory() as d:
            origin, work = pathlib.Path(d, "origin.git"), pathlib.Path(d, "work")
            git(d, "init", "-q", "--bare", "-b", "main", str(origin))
            git(d, "clone", "-q", str(origin), str(work))
            ident = ["-c", "user.name=t", "-c", "user.email=t@example.org"]
            (work / "manuscript.md").write_text("One.\nTwo.\n")
            git(work, "add", "-A"); git(work, *ident, "commit", "-qm", "start")
            (work / "manuscript.md").write_text("One.\n")
            git(work, "add", "-A"); git(work, *ident, "commit", "-qm", "cut two")
            sha = git(work, "rev-parse", "HEAD").strip()
            git(work, "push", "-q", "origin", "main")
            git(work, "fetch", "-q", "origin")
            reply = w.revert(Api(merge_sha=sha), 5, "bo", cwd=work)
            self.assertIn("compare/main...undo-5", reply)
            self.assertEqual(git(origin, "show", "undo-5:manuscript.md"), "One.\nTwo.\n")
            self.assertIn("already there", w.revert(Api(merge_sha=sha), 5, "bo", cwd=work))


if __name__ == "__main__":
    unittest.main()
