import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import revert as w  # noqa: E402


class Api:
    repo = "sci-commons/sci-commons"

    def __init__(self, merged=True, merge_sha=""):
        self.pr = {"merged_at": "2026-12-20T00:00:00Z" if merged else None, "merge_commit_sha": merge_sha}
        self.calls = []

    def get(self, path):
        return self.pr

    def call(self, method, path, body=None):
        self.calls.append((method, path, body))
        return {}


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


class RevertTests(unittest.TestCase):
    def test_only_a_merged_pull_request_can_be_undone(self):
        api = Api(merged=False)
        self.assertIn("hasn't yet", w.revert(api, 5, "anyone"))
        self.assertEqual(len(api.calls), 1)

    def test_anyone_gets_an_undo_branch_and_a_link(self):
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
            reply = w.revert(Api(merge_sha=sha), 5, "stranger", cwd=work)
            self.assertIn("compare/main...undo-5", reply)
            self.assertEqual(git(origin, "show", "undo-5:manuscript.md"), "One.\nTwo.\n")
            self.assertIn("already a branch", w.revert(Api(merge_sha=sha), 5, "stranger", cwd=work))


if __name__ == "__main__":
    unittest.main()
