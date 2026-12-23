"""Tests for the Scientific Commons tools. Run: python3 -m unittest discover -s tools/tests

Each test copies tools/ into a fresh temporary git repository and runs the
scripts there, so nothing touches the real repository.
"""
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

TOOLS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

AI = "\n\nCo-Authored-By: Claude <noreply@anthropic.com>"
AGENT_COAUTHOR = "\n\nCo-authored-by: copilot-swe-agent[bot] <198982749+Copilot@users.noreply.github.com>"


class Repo:
    def __init__(self):
        self.dir = pathlib.Path(tempfile.mkdtemp())
        shutil.copytree(TOOLS, self.dir / "tools", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        (self.dir / "priorities").mkdir()
        (self.dir / "docs").mkdir()
        (self.dir / "README.md").write_text(
            "Front-page copy stays here.\n\n<!-- PRIORITIES LIST START -->\n<!-- PRIORITIES LIST END -->\n",
            encoding="utf-8")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.org")
        self.git("config", "user.name", "Test")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        p = self.dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, msg="change", agent=True):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg + (AGENT_COAUTHOR if agent else ""))
        return self.git("rev-parse", "HEAD").strip()

    def run(self, script, *args, env=None):
        # The Actions set GITHUB_REPOSITORY; a test repository names its own in docs/config.json.
        e = {k: v for k, v in os.environ.items() if k != "GITHUB_REPOSITORY"}
        e.update(env or {})
        return subprocess.run([sys.executable, f"tools/{script}", *args], cwd=self.dir,
                              capture_output=True, text=True, env=e)

    def json(self, rel):
        return json.loads((self.dir / rel).read_text())

    def close(self):
        shutil.rmtree(self.dir)


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.r = Repo()

    def tearDown(self):
        self.r.close()

    # ids
    def test_assign_ids_numbers_new_questions_and_never_reuses(self):
        self.r.write("priorities/P-0002.md", "Old question?\n")
        self.r.write("priorities/new-b.md", "Second\nline?\n")
        self.r.write("priorities/new-a.md", "First?\n")
        out = self.r.run("assign_ids.py").stdout
        self.assertIn("new-a.md -> P-0003.md", out)
        self.assertEqual((self.r.dir / "priorities/P-0004.md").read_text(), "Second line?\n")
        (self.r.dir / "priorities/P-0004.md").unlink()
        self.r.write("priorities/new-c.md", "Third?\n")
        self.r.run("assign_ids.py")
        self.assertTrue((self.r.dir / "priorities/P-0005.md").exists())

    def test_build_orders_by_votes_and_lists_work(self):
        for n, q in [(1, "One?"), (2, "Two?"), (3, "Three?")]:
            self.r.write(f"priorities/P-000{n}.md", q + "\n")
        self.r.write("status/votes.json", json.dumps({"repo": "o/r", "items": {
            "P-0001": {"issue": 1, "votes": 1}, "P-0002": {"issue": 2, "votes": 5},
            "P-0003": {"issue": 3, "votes": 9, "closed": True}}}))
        self.r.write("projects/ada/P-0001-thing/PREREGISTRATION.md", "x")
        self.assertEqual(self.r.run("build_priorities.py").returncode, 0)
        text = (self.r.dir / "README.md").read_text()
        self.assertTrue(text.startswith("Front-page copy stays here."))
        self.assertIn("[README](README.md#priorities)", (self.r.dir / "PRIORITIES.md").read_text())
        self.assertLess(text.index("Two?"), text.index("One?"))
        self.assertIn("## Closed", text)
        self.assertIn("ada ([P-0001-thing](projects/ada/P-0001-thing): pre-registration planned)", text)
        self.assertEqual(self.r.json("docs/priorities.json")["items"][0]["id"], "P-0002")

    def test_preregistration_status(self):
        self.r.write("priorities/P-0001.md", "One?\n")
        for f in ("plan", "draft", "done", "found"):
            self.r.write(f"projects/ada/P-0001-{f}/PREREGISTRATION.md", "x")
        self.r.write("projects/ada/P-0001-found/RESULTS.md", "Written by: human\n\nNo effect, by hand.\n")
        self.r.write("projects/ada/P-0001-draft/RESULTS.md", "Tables only.\n")
        self.r.write("projects/ada/P-0001-notes/README.md", "no plan here")
        self.r.write("manuscripts/P-0001-a/manuscript.md", "Uses projects/ada/P-0001-draft.\n")
        self.r.write("manuscripts/P-0001-b/README.md", "From projects/ada/P-0001-done\n")
        self.r.write("manuscripts/P-0001-b/versions/v1.md", "First.\n")
        self.assertEqual(self.r.run("build_priorities.py").returncode, 0)
        pre = self.r.json("docs/priorities.json")["items"][0]["preregistrations"]
        self.assertEqual([(x["folder"], x["status"], [r["path"] for r in x["results"]]) for x in pre],
                         [("P-0001-plan", "Planned", []),
                          ("P-0001-found", "Results posted", ["projects/ada/P-0001-found/RESULTS.md"]),
                          ("P-0001-draft", "In progress", ["projects/ada/P-0001-draft/RESULTS.md"]),
                          ("P-0001-done", "Reported", [])])
        self.assertIn("pre-registration planned", (self.r.dir / "README.md").read_text())

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_preregistration_pages(self):
        self.r.write("priorities/P-0001.md", "Do sloths sleep upside down?\n")
        self.r.write("docs/config.json", '{"repo": "o/r"}')
        plan = ("# Pre-registration: sloths\n\nQuestion: [P-0001](../../../priorities/P-0001.md)\n\n"
                "<!-- template note -->\n<script>alert(1)</script>\n\n## Hypotheses\n\nH1: yes, $p < 0.05$.\n")
        self.r.write("projects/ada/P-0001-x/PREREGISTRATION.md", plan)
        self.r.write("projects/ada/P-0001-x/AMENDMENT-2026-12-05.md", "Sample size raised.\n")
        self.r.write("projects/lin/P-0001-y/RESULTS.md", "Pre-registration: projects/ada/P-0001-x\n")
        self.r.write("status/prereg-lock.json", '{"projects/ada/P-0001-x/PREREGISTRATION.md": {"locked_at": "2026-12-01"}}')
        self.r.write("docs/preregistrations/ada/P-0001-gone/index.html", "old")
        self.r.commit("plan")
        res = self.r.run("build_preregs.py", "--publish", "docs/preregistrations")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        page = (self.r.dir / "docs/preregistrations/ada/P-0001-x/index.html").read_text()
        self.assertIn("Do sloths sleep upside down?", page)
        self.assertIn("locked 2026-12-01", page)
        self.assertIn("results by lin", page)
        self.assertIn("Amendment, 2026-12-05", page)
        self.assertIn("https://github.com/o/r/blob/main/priorities/P-0001.md", page)
        self.assertIn("<math", page)
        self.assertNotIn("<script", page)  # raw HTML in a plan is shown as text, never run
        self.assertNotIn("template note", page)
        self.assertEqual((self.r.dir / "projects/ada/P-0001-x/PREREGISTRATION.md").read_text(), plan)  # untouched
        self.assertFalse((self.r.dir / "docs/preregistrations/ada/P-0001-gone").exists())

    def test_preregistration_pages_are_written_only_by_the_actions(self):
        self.assertFails(self.pr({"docs/preregistrations/ada/P-0001-x/index.html": "<p>hi</p>\n"},
                                 body="Written by: human"), "written by the GitHub Actions")

    def test_several_people_post_results_for_one_plan(self):
        self.r.write("priorities/P-0001.md", "One?\n")
        self.r.write("projects/ada/P-0001-x/PREREGISTRATION.md", "plan")
        self.r.write("projects/ada/P-0001-x/RESULTS.md", "Ran it myself.\n")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-12-01T00:00:00Z"}):
            self.r.commit("ada")
        self.r.write("projects/lin/P-0001-rerun/RESULTS.md", "**Pre-registration:** projects/ada/P-0001-x\n\nSame.\n")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-12-02T00:00:00Z"}):
            self.r.commit("lin")
        self.r.write("projects/kim/P-0001-again/RESULTS.md",
                     "Pre-registration: https://github.com/o/r/blob/main/projects/ada/P-0001-x/PREREGISTRATION.md\n")
        self.r.write("projects/kim/P-0001-again-2/RESULTS.md", "Pre-registration: projects/ada/P-0001-x/\n")
        self.r.write("projects/kim/P-0001-own/RESULTS.md", "Exploratory, no plan.\n")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-12-03T00:00:00Z"}):
            self.r.commit("kim")
        self.assertEqual(self.r.run("build_priorities.py").returncode, 0)
        pre = self.r.json("docs/priorities.json")["items"][0]["preregistrations"]
        self.assertEqual([x["folder"] for x in pre], ["P-0001-x"])  # results-only folders aren't plans
        self.assertEqual(pre[0]["status"], "Results posted")
        self.assertEqual([(r["user"], r["path"].split("/")[2]) for r in pre[0]["results"]],
                         [("ada", "P-0001-x"), ("lin", "P-0001-rerun"),
                          ("kim", "P-0001-again"), ("kim", "P-0001-again-2")])

    def test_results_must_name_a_real_plan(self):
        base = {"priorities/P-0001.md": "One?\n", "projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n"}
        self.assertFails(self.pr({"projects/lin/P-0001-y/RESULTS.md": "Pre-registration: projects/ada/P-0001-nope\n"},
                                 base_files=base, body="Written by: human"), "has no PREREGISTRATION.md")
        self.again()
        self.assertFails(self.pr({"projects/lin/P-0001-y/RESULTS.md": "Pre-registration: ada's plan\n"},
                                 base_files=base, body="Written by: human"), "isn't a plan's folder")
        self.again()
        self.assertPasses(self.pr({"projects/lin/P-0001-y/RESULTS.md": "Pre-registration: projects/ada/P-0001-x\n"},
                                  base_files=base, body="Written by: human"))

    def test_results_page_in_any_layout_passes(self):
        base = {"priorities/P-0001.md": "One?\n", "projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n",
                "status/prereg-lock.json": '{"projects/ada/P-0001-x/PREREGISTRATION.md": {"locked_at": "2026-12-01"}}'}
        self.assertPasses(self.pr({"projects/ada/P-0001-x/RESULTS.md": "It didn't work. H1 not supported.\n"},
                                  base_files=base, body="Written by: human"))

    # idea box
    def test_import_ideas_light_check(self):
        sys.path.insert(0, str(self.r.dir / "tools"))
        try:
            for m in ("commons", "assign_ids", "import_ideas", "issue_forms", "votes"):
                sys.modules.pop(m, None)
            import import_ideas
            ideas = [(1, "Does sleep\nchange cortical thickness?"), (2, "see http://a http://b http://c"),
                     (3, "buy now"), (4, "Does sleep change cortical thickness?"),
                     (5, "Write me at x@example.org about cortical thickness"),
                     (6, "Is this scan normal? https://github.com/user-attachments/files/1/x.csv")]
            new, held = import_ideas.take(ideas)
            self.assertEqual(new, {1: "P-0001.md", 2: "P-0002.md", 3: "P-0003.md"})  # no spam check
            self.assertEqual(held, {4: "already on the list", 5: "holds an email address or phone number",
                                    6: "holds an attached file"})
            q = (self.r.dir / "priorities/P-0001.md").read_text()
            self.assertEqual(q, "Does sleep change cortical thickness?\n")
        finally:
            sys.path.pop(0)
            for m in ("commons", "assign_ids", "import_ideas", "issue_forms", "votes"):
                sys.modules.pop(m, None)

    def test_issue_form_parse(self):
        sys.path.insert(0, str(TOOLS))
        try:
            from issue_forms import parse
        finally:
            sys.path.pop(0)
        body = "### Manuscript\n\nm\n\n### Draft\n\n_No response_\n\n### Review\n\nLine one.\n\nLine two.\n"
        self.assertEqual(parse(body), {"manuscript": "m", "draft": "", "review": "Line one.\n\nLine two."})
        relayed = "### Question\n\nDoes sleep matter?\n\n<!-- Shared through the website's idea box. -->\n"
        self.assertEqual(parse(relayed), {"question": "Does sleep matter?"})
        # headings typed in the review stay in it, even ones named like a field
        review = "### Major points\n\nOne.\n\n### Scope\n\nToo wide.\n\n### Review\n\n### Name\n\nTwo."
        self.assertEqual(parse(f"### Manuscript\n\nm\n\n### Scope\n\nTable 1\n\n### Review\n\n{review}\n"),
                         {"manuscript": "m", "scope": "Table 1", "review": review})

    def test_prereg_lock_detects_change(self):
        self.r.write("projects/ada/P-0001-x/PREREGISTRATION.md", "plan\n")
        self.assertEqual(self.r.run("prereg_lock.py").returncode, 0)
        self.assertIn("projects/ada/P-0001-x/PREREGISTRATION.md", self.r.json("status/prereg-lock.json"))
        self.r.write("projects/ada/P-0001-x/PREREGISTRATION.md", "new plan\n")
        self.assertEqual(self.r.run("prereg_lock.py").returncode, 1)

    # pull request checks
    def pr(self, files, msg="change", author="ada", labels="", base_files=None, agent=True, body=None):
        self.r.write("README.md", "x\n")
        for rel, text in (base_files or {}).items():
            self.r.write(rel, text)
        base = self.r.commit("base")
        self.r.git("checkout", "-q", "-b", "pr")
        for rel, text in files.items():
            if text is None:
                (self.r.dir / rel).unlink()
            else:
                self.r.write(rel, text)
        self.r.commit(msg, agent=agent)
        env = {"PR_AUTHOR": author, "PR_LABELS": labels}
        if body is not None:
            env["PR_BODY"] = body
        return self.r.run("check_pr.py", "--base", base, env=env)

    def assertFails(self, res, words):
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn(words, res.stdout)

    def assertPasses(self, res):
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_prereg_in_own_folder_passes_even_if_agent_written(self):
        self.assertPasses(self.pr({"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n"}, msg="prereg" + AI))

    def test_several_preregs_for_one_question_in_one_folder_pass(self):
        lock = json.dumps({"projects/ada/P-0001-x/PREREGISTRATION.md": {"sha256": "x"}})
        base = {"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n", "status/prereg-lock.json": lock}
        self.assertPasses(self.pr({"projects/ada/P-0001-y/PREREGISTRATION.md": "second plan\n"}, base_files=base))

    def test_build_links_every_folder_for_a_question(self):
        self.r.write("priorities/P-0001.md", "Q?\n")
        self.r.write("projects/ada/P-0001-x/PREREGISTRATION.md", "a")
        self.r.write("projects/ada/P-0001-y/PREREGISTRATION.md", "b")
        self.r.run("build_priorities.py")
        text = (self.r.dir / "README.md").read_text()
        self.assertIn("ada ([P-0001-x](projects/ada/P-0001-x): pre-registration planned, [P-0001-y](projects/ada/P-0001-y): pre-registration planned)", text)

    def test_prereg_and_its_work_may_go_in_together(self):
        self.assertPasses(self.pr({"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n",
                                   "projects/ada/P-0001-x/analysis.py": "print(1)\n"}))

    def test_analysis_after_lock_passes_and_locked_prereg_cannot_change(self):
        lock = json.dumps({"projects/ada/P-0001-x/PREREGISTRATION.md": {"sha256": "x"}})
        base = {"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n", "status/prereg-lock.json": lock}
        self.assertPasses(self.pr({"projects/ada/P-0001-x/analysis.py": "print(1)\n"}, msg="a" + AI,
                                  base_files=base))

    def test_locked_prereg_edit_fails(self):
        lock = json.dumps({"projects/ada/P-0001-x/PREREGISTRATION.md": {"sha256": "x"}})
        base = {"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n", "status/prereg-lock.json": lock}
        self.assertFails(self.pr({"projects/ada/P-0001-x/PREREGISTRATION.md": "new plan\n"}, base_files=base),
                         "locked pre-registration")

    # datasets and data: the repository never holds data
    LIST = "# restricted\nLBCC, Lifespan Brain Chart Consortium  # aggregate\nADNI\n"

    def test_no_data_folder(self):
        self.assertFails(self.pr({"data/rbc/thickness.tsv": "participant_id\tct\nsub-1\t2.5\n"}),
                         "participant-level column")

    def test_data_files_fail_whatever_the_labels(self):
        self.assertFails(self.pr({"projects/ada/brain.nii.gz": "x"}, labels="infra,data-reviewed"), "never holds data")

    def test_binaries_fail_outside_the_picture_folders(self):
        png = "\x89PNG\r\n\x1a\n\0\0"
        self.assertFails(self.pr({"projects/ada/fig.png": png}), "only pictures in docs/assets/")
        self.again()
        self.assertFails(self.pr({"projects/ada/report.pdf": "%PDF-1.4\0"}), "is a binary file")
        self.again()
        self.assertFails(self.pr({"projects/ada/tool": "MZ\0\0\0"}), "is a binary file")
        self.again()
        self.assertPasses(self.pr({"docs/assets/logo.png": png}, labels="infra"))

    def test_number_next_to_restricted_dataset_fails_whatever_the_labels(self):
        base = {"datasets/restricted.txt": self.LIST}
        text = "In LBCC the effect was 0.42 (2026-12-18).\n"
        self.assertFails(self.pr({"projects/ada/x/RESULT.md": text}, base_files=base), "restricted dataset LBCC")
        self.again()
        self.assertFails(self.pr({"projects/ada/x/RESULT.md": text}, base_files=base, labels="infra,data-reviewed"),
                         "restricted dataset LBCC")
        self.again()
        long = "The Lifespan Brain Chart Consortium had 0.42.\n"
        self.assertFails(self.pr({"projects/ada/x/RESULT.md": long}, base_files=base), "Lifespan Brain Chart Consortium")

    def test_naming_restricted_dataset_with_only_dates_passes(self):
        base = {"datasets/restricted.txt": self.LIST}
        self.assertPasses(self.pr({"projects/ada/x/PLAN.md": "Uses LBCC, checked 2026-12-18 and in 2025.\n"},
                                  base_files=base))

    def test_adding_a_restricted_name_passes_and_removing_one_needs_infra(self):
        base = {"datasets/restricted.txt": self.LIST}
        self.assertPasses(self.pr({"datasets/restricted.txt": self.LIST + "HRS\n"}, base_files=base))
        self.again()
        self.assertFails(self.pr({"datasets/restricted.txt": "LBCC\n"}, base_files=base), "removing ADNI")
        self.again()
        self.assertPasses(self.pr({"datasets/restricted.txt": "LBCC\n"}, base_files=base, labels="infra"))

    def test_a_name_removed_in_the_same_pull_request_still_counts(self):
        base = {"datasets/restricted.txt": self.LIST}
        self.assertFails(self.pr({"datasets/restricted.txt": "LBCC\n", "projects/ada/x/R.md": "ADNI had 412.\n"},
                                 base_files=base, labels="infra"), "restricted dataset ADNI")

    def test_datasets_holds_only_the_list_and_its_readme(self):
        self.assertFails(self.pr({"datasets/rbc/2026-01-01.md": "---\naccess: public\n---\n"}),
                         "holds only README.md, restricted.txt and no-ai.txt")

    # template blanks left in a new pre-registration or manuscript
    def test_unfilled_template_blanks_fail_with_what_to_fill_in(self):
        self.assertFails(self.pr({"projects/YOUR-GITHUB-NAME/P-XXXX-plan/PREREGISTRATION.md": "# Plan\n\nQuestion: P-XXXX\n"}),
                         "put your GitHub account name there")
        self.again()
        self.assertFails(self.pr({"manuscripts/P-0001-x/README.md": "# T\n\nQuestion: P-XXXX\n"}),
                         "still says P-XXXX: put the question's number")
        self.again()
        self.assertPasses(self.pr({"projects/ada/P-0001-plan/PREREGISTRATION.md": "# Plan\n\nQuestion: P-0001\n"},
                                  base_files={"priorities/P-0001.md": "Q?\n"}))

    # no-AI datasets: code naming them can't be AI-written
    NO_AI = "# no AI\nHRS, Health and Retirement Study\nSHARE\n"

    def test_ai_written_code_naming_a_no_ai_dataset_fails(self):
        base = {"datasets/no-ai.txt": self.NO_AI}
        code = {"projects/ada/P-0002-x/clean.py": "import pandas as pd\nhrs = pd.read_stata('HRS core.dta')\n"}
        self.assertFails(self.pr(code, base_files=base), "forbid using AI tools")
        self.again()
        self.assertFails(self.pr(code, base_files=base, agent=False, body="Written by: mixed"), "forbid using AI tools")
        self.again()
        self.assertFails(self.pr({"projects/ada/P-0002-x/a.R": "d <- read_dta('Health and Retirement Study')\n"},
                                 base_files=base, labels="infra"), "Health and Retirement Study")

    def test_human_code_and_ai_plans_naming_a_no_ai_dataset_pass(self):
        base = {"datasets/no-ai.txt": self.NO_AI}
        code = {"projects/ada/P-0002-x/clean.py": "hrs = read('HRS core.dta')\n"}
        self.assertPasses(self.pr(code, base_files=base, agent=False, body="Written by: human"))
        self.again()
        self.assertPasses(self.pr({"projects/ada/P-0002-x/PREREGISTRATION.md": "We will use HRS.\n"},
                                  base_files=base))
        self.again()
        self.assertPasses(self.pr({"projects/ada/x/share.py": "share = 0.5\n"}, base_files=base))

    def test_adding_a_no_ai_name_passes_and_removing_one_needs_infra(self):
        base = {"datasets/no-ai.txt": self.NO_AI}
        self.assertPasses(self.pr({"datasets/no-ai.txt": self.NO_AI + "ELSA\n"}, base_files=base))
        self.again()
        self.assertFails(self.pr({"datasets/no-ai.txt": "HRS\n"}, base_files=base), "is a rule change")
        self.again()
        self.assertFails(self.pr({"datasets/no-ai.txt": None}, base_files=base), "never removed or renamed")
        self.again()
        self.assertPasses(self.pr({"datasets/no-ai.txt": "HRS\n"}, base_files=base, labels="infra"))

    def test_locked_prereg_can_be_withdrawn_only_with_infra(self):
        lock = json.dumps({"projects/ada/P-0001-x/PREREGISTRATION.md": {"sha256": "x"}})
        base = {"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n", "status/prereg-lock.json": lock}
        self.assertFails(self.pr({"projects/ada/P-0001-x/PREREGISTRATION.md": None}, base_files=base),
                         "locked pre-registration")
        self.r.git("checkout", "-q", "main")
        self.r.git("branch", "-q", "-D", "pr")
        self.assertPasses(self.pr({"projects/ada/P-0001-x/PREREGISTRATION.md": None}, base_files=base, labels="infra"))

    # manuscripts
    Q = {"priorities/P-0001.md": "Does sleep matter?\n"}
    M = "manuscripts/P-0001-sleep"
    MS = {**Q, f"{M}/README.md": "# A title\n\nQuestion: P-0001\n"
                                 "Discussion: https://github.com/o/r/discussions/1\n",
          f"{M}/manuscript.md": "# Introduction\n\nSleep matters.\nIt really does, e.g. for memory.\n"}
    REVIEW = "---\nreviewer: Ada Lovelace <ada@example.org>\nwritten-by: human\ndate: 2026-12-19\nscope: all\n---\nLooks fine.\n"
    STATUS = "---\nby: Ada Lovelace <ada@example.org>\nvenue: A Journal\nversion: v1\n---\n"

    def new_ms(self, **kw):
        files = {k: v for k, v in self.MS.items() if k not in self.Q}
        return self.pr(files, base_files=self.Q, msg="m" + AI, **kw)

    def again(self):
        self.r.git("checkout", "-q", "main")
        self.r.git("branch", "-q", "-D", "pr")

    def test_new_manuscript_passes_and_says_who_wrote_it(self):
        self.assertPasses(self.new_ms(body="First draft.\n\nWritten by: AI"))
        self.again()
        # Labelling is on trust: a pull request without the line still passes.
        self.assertPasses(self.new_ms(body="First draft."))

    def test_manuscript_line_breaks_citations_and_discussion_lines_are_not_checked(self):
        files = {f"{self.M}/README.md": "# A title\n\nQuestion: P-0001\nDiscussion: none\n",
                 f"{self.M}/manuscript.md": "# Intro\n\nSleep matters. It really does [@nobody2026].\n"}
        res = self.pr(files, base_files=self.Q)
        self.assertPasses(res)
        self.assertNotIn("::warning", res.stdout)
        self.again()
        two = {f"{self.M}/manuscript.md": "# Introduction\n\nSleep matters. It really does [@smith2020].\n"}
        self.assertPasses(self.pr(two, base_files=self.MS, body="Written by: human"))

    def test_manuscript_folder_starts_with_an_existing_question(self):
        readme = "# T\n\nQuestion: {q}\nDiscussion: https://github.com/o/r/discussions/1\n"
        self.assertFails(self.pr({"manuscripts/sleep/README.md": readme.format(q="P-0001")}, base_files=self.Q),
                         "named P-NNNN")
        self.again()
        self.assertFails(self.pr({"manuscripts/P-0009-sleep/README.md": readme.format(q="P-0009")}, base_files=self.Q),
                         "not a question")
        self.again()
        self.assertPasses(self.pr({"manuscripts/P-0001-sleep-lab/README.md": readme.format(q="P-0001")},
                                  base_files=self.Q))

    def test_anyone_edits_the_text(self):
        edit = {f"{self.M}/manuscript.md": "# Introduction\n\nSleep matters a lot.\nIt really does, e.g. for memory.\n"}
        self.assertPasses(self.pr(edit, base_files=self.MS, author="lin", body="Written by: human"))

    def test_reviews_notes_and_versions_are_only_added(self):
        base = {**self.MS, f"{self.M}/reviews/r1.md": "Old review.\n"}
        self.assertFails(self.pr({f"{self.M}/reviews/r1.md": "Changed.\n"}, base_files=base), "only takes new files")

    def test_human_review_name_is_optional(self):
        self.assertPasses(self.pr({f"{self.M}/reviews/r1.md": "Looks fine.\n"}, base_files=self.MS, agent=False))
        self.again()
        self.assertPasses(self.pr({f"{self.M}/reviews/r1.md": self.REVIEW.replace(" <ada@example.org>", "")},
                                  base_files=self.MS, agent=False))
        self.again()
        self.assertPasses(self.pr({f"{self.M}/reviews/r1.md": self.REVIEW}, base_files=self.MS, agent=False))

    def test_a_preprint_names_a_released_version(self):
        status = {f"{self.M}/status/2026-12-20-preprint.md": self.STATUS}
        signed = {**self.MS, f"{self.M}/versions/v1.md": "First version.\n"}
        self.assertPasses(self.pr(status, base_files=signed, author="lin", agent=False))
        self.again()
        self.assertFails(self.pr({f"{self.M}/status/2026-12-20-preprint.md": self.STATUS.replace("v1", "v2")},
                                 base_files=signed, author="lin", agent=False), "only a released version")
        self.again()
        self.assertFails(self.pr({f"{self.M}/status/2026-12-20-submitted.md": self.STATUS}, base_files=signed,
                                 author="lin", agent=False), "preprint.md or YYYY-MM-DD-published.md")
        self.again()
        self.assertFails(self.pr({f"{self.M}/status/2026-12-20-published.md": "Out!\n"}, base_files=signed,
                                 author="lin", agent=False), "venue")

    def test_version_comes_alone_and_in_order(self):
        self.assertPasses(self.pr({f"{self.M}/versions/v1.md": "First release.\n"}, base_files=self.MS))
        self.again()
        self.assertFails(self.pr({f"{self.M}/versions/v1.md": "First.\n", f"{self.M}/manuscript.md": "# Methods\n"},
                                 base_files=self.MS, body="Written by: human"), "pull request of its own")
        self.again()
        self.assertFails(self.pr({f"{self.M}/versions/v2.md": "Second.\n"}, base_files=self.MS), "no gaps")

    PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                        "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")

    def test_only_the_manuscripts_own_figures_go_in_word_and_pdf(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import build_manuscript as b
        finally:
            sys.path.pop(0)
        text = ("---\nbibliography: /etc/passwd\n---\n\n![Fig 1](figures/a.png)\n![Up](../x.png)\n"
                "![Abs](/etc/a.png)\n![Far](https://example.org/b.png)\n![Gone](figures/c.png)\n")
        out = b.safe(text, ["figures/a.png"])
        self.assertIn("![Fig 1](figures/a.png)", out)
        for gone in ("../x.png", "/etc/a.png", "example.org", "figures/c.png", "bibliography"):
            self.assertNotIn(gone, out)
        self.assertIn("[figure: Far]", out)
        self.assertEqual(b.safe(text), text)  # the web page keeps every image link
        folder = self.r.dir / self.M
        (folder / "figures").mkdir(parents=True)
        (folder / "figures/a.png").write_bytes(self.PNG)
        (folder / "figures/fake.png").write_bytes(b"not a picture")
        (folder / "figures/notes.txt").write_text("hi")
        (folder / "figures/link.png").symlink_to(self.r.dir / "README.md")
        old = b.ROOT
        b.ROOT = self.r.dir
        try:
            self.assertEqual(sorted(b.figure_files(folder)), ["figures/a.png"])
        finally:
            b.ROOT = old

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_formulas_render_as_mathml_with_no_scripts(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        self.r.write(f"{self.M}/manuscript.md", "# Methods\n\nThe rate is $\\alpha = 0.05$.\n\n"
                                                "$$\\lambda = \\frac{1}{\\sqrt{1 - R^2}}$$\n")
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        page = (self.r.dir / self.M / "_build/index.html").read_text()
        self.assertEqual(page.count("<math"), 2)
        self.assertNotIn("<script", page)  # no MathJax, and no polyfill.io
        self.assertNotIn("polyfill", page)

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_html_in_a_manuscript_shows_as_text(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        self.r.write(f"{self.M}/manuscript.md", "# Methods\n\n<!-- a note for editors -->\n"
                                                "<script>location='https://example.org'</script>\n\n"
                                                '<a href="javascript:alert(1)" onclick="x()">click</a>\n\n'
                                                "[tap](javascript:alert(2)) and <data:text/html,hi>\n")
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        page = (self.r.dir / self.M / "_build/index.html").read_text()
        self.assertNotIn("<script", page)
        self.assertNotIn("<a href=\"javascript", page)
        self.assertNotRegex(page, r'(href|src)="\s*(javascript|data):')  # Markdown links to scripts are made harmless
        self.assertIn("&lt;script&gt;", page)  # shown as text
        self.assertIn("&lt;a href=", page)
        self.assertNotIn("a note for editors", page)

    def test_figures_publish_with_the_page_and_leave_with_the_manuscript(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        self.r.write(f"{self.M}/manuscript.md", "# Introduction\n\n![A sleeping sloth.](figures/a.png)\n")
        (self.r.dir / self.M / "figures").mkdir(parents=True)
        (self.r.dir / self.M / "figures/a.png").write_bytes(self.PNG)
        self.r.write("docs/config.json", '{"repo": "o/r"}')
        self.r.commit("start", agent=False)
        self.r.write(f"{self.M}/versions/v1.md", "First release.\n")
        self.r.commit("v1", agent=False)
        out = self.r.dir / "docs/manuscripts" / "P-0001-sleep"
        publish = lambda: self.r.run("build_manuscript.py", "--all", "--publish", "docs/manuscripts")
        self.assertEqual(publish().returncode, 0)
        self.assertEqual((out / "figures/a.png").read_bytes(), self.PNG)
        self.assertEqual((out / "v1/figures/a.png").read_bytes(), self.PNG)
        (self.r.dir / self.M / "figures/a.png").unlink()
        self.r.commit("drop the figure", agent=False)
        self.assertEqual(publish().returncode, 0)
        self.assertFalse((out / "figures").exists())
        self.assertTrue((out / "v1/figures/a.png").is_file())  # a released version keeps its own

    def test_living_draft_frozen_versions_and_publish(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        self.r.write("docs/config.json", '{"repo": "o/r"}')
        # Only a README that keeps the list's markers gets the list.
        self.r.write("README.md", "Intro.\n\n<!-- MANUSCRIPTS LIST START -->\n<!-- MANUSCRIPTS LIST END -->\n")
        self.r.commit("start\n\nWritten-by: ai", agent=False)
        self.r.write(f"{self.M}/versions/v1.md", "First release.\n")
        self.r.commit("v1", agent=False)
        self.r.write(f"{self.M}/manuscript.md", "# Introduction\n\nSleep matters a lot.\n")
        self.r.commit("edit\n\nWritten-by: human", agent=False)
        self.r.write(f"{self.M}/versions/v2.md", "Second release.\n")
        self.r.commit("v2", agent=False)
        out = self.r.dir / "docs/manuscripts" / "P-0001-sleep"

        def publish():
            res = self.r.run("build_manuscript.py", "--all", "--publish", "docs/manuscripts", "--readme", "README.md")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            return self.r.json("docs/manuscripts/index.json")["manuscripts"][0]
        e = publish()
        self.assertEqual((e["category"], e["written"], e["versions"], e["question"], e["built"]),
                         ("Pending human review", "mixed", ["v1", "v2"], "P-0001", ["v1", "v2"]))
        changes = (out / "v2/changes.html").read_text()
        self.assertIn("− It really does, e.g. for memory.", changes)
        self.assertIn("+ Sleep matters a lot.", changes)
        (out / "v1/marker").write_text("kept")
        self.r.write(f"{self.M}/manuscript.md", "# Introduction\n\nSleep matters most.\n")
        self.r.commit("edit again\n\nWritten-by: human", agent=False)
        self.assertEqual(publish()["built"], [])  # versions are frozen: never rebuilt
        self.assertTrue((out / "v1/marker").is_file())
        self.r.write(f"{self.M}/reviews/r0.md", self.REVIEW)  # names no version: not the newest
        self.assertEqual(publish()["category"], "Pending human review")
        self.r.write(f"{self.M}/reviews/r1.md", self.REVIEW.replace("date:", "version: v2\ndate:"))
        self.assertEqual(publish()["category"], "Human reviewed")
        self.r.write(f"{self.M}/status/2026-12-20-preprint.md", self.STATUS.replace("A Journal", "bioRxiv"))
        e = publish()
        self.assertEqual((e["category"], [b["kind"] for b in e["badges"]]), ("Preprint", ["Preprint"]))
        self.r.write(f"{self.M}/status/2026-12-21-published.md", self.STATUS.replace("v1", "v2") + "link: https://doi.org/x\n")
        e = publish()
        self.assertEqual((e["category"], e["venue"]), ("Published", "A Journal"))
        self.assertEqual([(b["kind"], b["version"]) for b in e["badges"]], [("Preprint", "v1"), ("Published", "v2")])
        readme = (self.r.dir / "README.md").read_text()
        self.assertIn("### Published", readme)
        self.assertIn(f"(https://o.github.io/r/{self.M}/)", readme)
        self.assertEqual(readme.count("<!-- MANUSCRIPTS LIST START -->"), 1)
        publish()
        self.assertEqual((self.r.dir / "README.md").read_text(), readme)

    def test_build_request_names_a_folder_and_a_state_of_main(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        first = self.r.commit("start", agent=False)
        self.r.write(f"{self.M}/manuscript.md", "# Introduction\n\nLater.\n")
        self.r.commit("later", agent=False)
        self.r.git("tag", "v-test")
        self.r.git("checkout", "-q", "-b", "side")
        self.r.write(f"{self.M}/manuscript.md", "Unmerged.\n")
        side = self.r.commit("side", agent=False)
        self.r.git("checkout", "-q", "main")
        code = ("import build_request as b, json;"
                "print(json.dumps([b.parse('/build P-0001-sleep v-test'), b.parse('/build ../etc x'),"
                f"b.resolve('P-0001-sleep', '{first[:10]}'), b.resolve('P-0001-sleep', 'v-test'),"
                f"b.resolve('P-0001-sleep', '{side}'), b.resolve('P-0001-sleep', '2001-01-01'),"
                "b.resolve('P-0009-none', 'v-test'), b.resolve('P-0001-sleep', '$(rm -rf)')]))")
        res = subprocess.run([sys.executable, "-c", code], cwd=self.r.dir / "tools", capture_output=True, text=True,
                             env=dict(os.environ, SCI_COMMONS_ROOT=str(self.r.dir)))
        out = json.loads(res.stdout or "null")
        self.assertIsNotNone(out, res.stderr)
        self.assertEqual(out[0], ["P-0001-sleep", "v-test", ""])
        self.assertIn("not a manuscript folder", out[1][2])
        self.assertEqual(out[2], [first, ""])
        self.assertEqual(out[3][1], "")
        self.assertIn("only states of main", out[4][1])
        self.assertIn("nothing on main", out[5][1])
        self.assertIn("had no manuscript.md or manuscript.qmd", out[6][1])
        self.assertIn("not a commit, tag or date", out[7][1])

    def test_manuscripts_list_is_generated(self):
        start, end = "<!-- MANUSCRIPTS LIST START -->", "<!-- MANUSCRIPTS LIST END -->"
        self.r.write("README.md", f"x\n{start}\nold\n{end}\n")
        base = self.r.commit("base")
        self.r.git("checkout", "-q", "-b", "pr")
        self.r.write("README.md", f"x\n{start}\nmine\n{end}\n")
        self.r.commit("edit")
        self.assertFails(self.r.run("check_pr.py", "--base", base, env={"PR_AUTHOR": "ada", "PR_LABELS": ""}),
                         "generated manuscripts list")

    def test_website_matches_readme(self):
        res = subprocess.run([sys.executable, str(TOOLS / "build_site.py"), "--check"], capture_output=True, text=True,
                             env={**os.environ, "SCI_COMMONS_ROOT": str(TOOLS.parent)})
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_website_builder_turns_markdown_into_html(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import build_site
        finally:
            sys.path.pop(0)
        out = build_site.blocks("Hi **you** <x> and [rules](GOVERNANCE.md), `a<b`.\n\n1. **One:** [site](https://e.org)\n2. Two")
        self.assertIn("<b>you</b> &lt;x&gt;", out)
        self.assertIn('data-path="/blob/main/GOVERNANCE.md"', out)
        self.assertIn("<code>a&lt;b</code>", out)
        self.assertIn('<ol>\n  <li><b>One:</b> <a href="https://e.org">site</a></li>\n  <li>Two</li>\n</ol>', out)
        self.assertIn('data-path="/tree/main/datasets/"', build_site.blocks("[d](datasets/)"))
        part = build_site.render("# T\n\nHi.\n\n## Contribute\n\nEveryone can help.\n\n**More steps**\n\n- Vote.\n")["CONTRIBUTE"]
        self.assertIn('id="agent-prompt"', part)  # the agent box stays
        self.assertIn("Everyone can help.", part)
        self.assertNotIn("Vote.", part)  # the rest is left to the README
        self.assertIn("In your browser, you can ask a question without an account.", part)
        self.assertIn('data-path="/blob/main/README.md#contribute"', part)

    def test_vote_counter_never_checks_out_pull_request_code(self):
        flow = (TOOLS.parent / ".github/workflows/automerge.yml").read_text()
        self.assertIn("tools/governance.py", flow)
        self.assertNotIn("pull_request.head", flow)

    def test_review_form_import(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        self.r.write("datasets/restricted.txt", "SECRETCOHORT\n")
        sys.path.insert(0, str(self.r.dir / "tools"))
        mods = ("commons", "build_manuscript", "check_pr", "import_reviews", "issue_forms", "votes")
        try:
            for m in mods:
                sys.modules.pop(m, None)
            import import_reviews
            ok = {"manuscript": "P-0001-sleep", "name": "Ada Lovelace", "email": "ada@example.org", "review": "Clear and careful."}
            table = "\n".join(f"{i},1.{i},2.{i}" for i in range(6))
            written, held = import_reviews.take([
                (11, "ada", ok),
                (12, "lin", {**ok, "email": "not-an-email"}),
                (13, "lin", {**ok, "manuscript": "nope"}),
                (14, "lin", {**ok, "review": "SECRETCOHORT has 412 people."}),
                (15, "lin", {**ok, "review": table}),
                (16, "lin", {**ok, "review": "See https://github.com/user-attachments/files/9/data.csv"}),
                (17, "lin", {**ok, "name": "Lin", "email": ""}),  # a name alone is fine
                (18, "lin", {**ok, "name": "", "email": ""}),  # so is no name at all
            ], day="2026-12-20")
        finally:
            sys.path.pop(0)
            for m in mods:
                sys.modules.pop(m, None)
        self.assertEqual(written, {11: f"{self.M}/reviews/2026-12-20-review-11.md",
                                   15: f"{self.M}/reviews/2026-12-20-review-15.md",  # a pasted table is fine
                                   17: f"{self.M}/reviews/2026-12-20-review-17.md",
                                   18: f"{self.M}/reviews/2026-12-20-review-18.md"})
        text = (self.r.dir / written[11]).read_text()
        for line in ("reviewer: Ada Lovelace <ada@example.org>", "github: @ada", "version: current text", "issue #11"):
            self.assertIn(line, text)
        self.assertIn("reviewer: Lin\nwritten-by: human\n", (self.r.dir / written[17]).read_text())
        self.assertIn("reviewer: anonymous\n", (self.r.dir / written[18]).read_text())
        self.assertEqual(sorted(held.values()), [
            "has a name with < or >, or an email that isn't valid",
            "holds more than one file, or a file other than DOCX or PDF",
            "names a restricted dataset next to a number", "names no known manuscript"])
        self.assertEqual(len(list((self.r.dir / f"{self.M}/reviews").glob("*.md"))), 4)

    def test_review_form_takes_docx_with_comments(self):
        import io, zipfile
        def docx(extra=None):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as z:
                z.writestr("word/document.xml", '<w:document><w:body><w:p><w:r><w:t>The methods are sound.</w:t>'
                                                '</w:r></w:p></w:body></w:document>')
                z.writestr("word/comments.xml", '<w:comments><w:comment w:id="0" w:author="Ada"><w:p><w:r>'
                                                '<w:t>Cite the RBC paper here.</w:t></w:r></w:p></w:comment></w:comments>')
                for name, data in (extra or {}).items():
                    z.writestr(name, data)
            return buf.getvalue()
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        sys.path.insert(0, str(self.r.dir / "tools"))
        mods = ("commons", "build_manuscript", "check_pr", "import_reviews", "issue_forms", "votes")
        try:
            for m in mods:
                sys.modules.pop(m, None)
            import import_reviews
            files = {"1/review.docx": docx(), "2/review.docx": docx({"word/vbaProject.bin": "x"}),
                     "3/review.docx": docx({"word/embeddings/sheet.xlsx": "x"}), "4/notes.xlsx": b"x",
                     "5/review.docx": docx({"word/charts/chart1.xml": "<c:chartSpace/>"})}
            import_reviews.fetch_attachment = lambda url: files[url.split("files/")[1]]
            base = {"manuscript": "P-0001-sleep", "name": "Ada Lovelace", "email": "ada@example.org"}
            link = "https://github.com/user-attachments/files/{}"
            written, held = import_reviews.take([
                (21, "ada", {**base, "review": "My review: " + link.format("1/review.docx")}),
                (22, "ada", {**base, "review": link.format("2/review.docx")}),
                (23, "ada", {**base, "review": link.format("3/review.docx")}),
                (24, "ada", {**base, "review": link.format("4/notes.xlsx")}),
                (25, "ada", {**base, "review": link.format("5/review.docx")}),  # charts are fine
            ], day="2026-12-20")
        finally:
            sys.path.pop(0)
            for m in mods:
                sys.modules.pop(m, None)
        self.assertEqual(list(written), [21, 25])
        md = (self.r.dir / written[21]).read_text()
        self.assertIn("My review: [Attached DOCX](2026-12-20-review-21.docx)", md)
        self.assertNotIn("Comments in the attached", md)
        self.assertNotIn("The methods are sound.", md)  # the attachment is linked, never copied in
        self.assertNotIn("Cite the RBC paper here.", md)  # nor are its comments
        self.assertTrue((self.r.dir / f"{self.M}/reviews/2026-12-20-review-21.docx").is_file())
        self.assertEqual(held, {22: "has a DOCX file that holds macros",
                                23: "has a DOCX file that holds embedded files, which can carry data or programs",
                                24: "holds more than one file, or a file other than DOCX or PDF"})

    def test_build_lists_tagged_reviewers(self):
        for rel, text in {**self.MS, f"{self.M}/reviews/r1.md": self.REVIEW,
                          f"{self.M}/todo.md": "Anything people like.\n"}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        self.assertIn("It really does", out)
        self.assertIn("Living draft", out)
        self.assertIn("| Ada Lovelace (ada at example.org) | human review |", out)
        self.assertNotIn("(human review, anonymous)", out)

    def test_anonymous_reviews_and_responses_show_on_the_page(self):
        for rel, text in {**self.MS, f"{self.M}/reviews/r1.md": self.REVIEW,
                          f"{self.M}/reviews/r2.md": "---\nwritten-by: human\n---\n\nUnsigned, and fine.\n",
                          f"{self.M}/notes/reply.md": "---\nresponds-to: r1.md\n---\n\nThanks, fixed.\n",
                          f"{self.M}/notes/other.md": "A change note.\n"}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        self.assertIn("### r2 (human review, anonymous)", out)
        self.assertLess(out.index("### r1 "), out.index("#### Response (AI-written)"))
        self.assertLess(out.index("Thanks, fixed."), out.index("### r2 "))
        # Each review shows a preview, a link to the whole review and a Respond link with the header filled in.
        self.assertIn(f"/blob/main/{self.M}/reviews/r2.md)", out)
        self.assertIn("[Read the full review](https://github.com/", out)
        self.assertIn("[Read the full response](", out)
        self.assertIn(f"/new/main/{self.M}/notes?filename=", out)
        self.assertIn("written-by%3A%20human", out)
        self.assertIn("responds-to%3A%20r2.md", out)
        self.assertNotIn("A change note.", out)
        self.assertNotIn("| anonymous", out)

    def test_written_by_line_labels_each_file(self):
        for rel, text in {**self.MS, f"{self.M}/reviews/m.md": "---\nwritten-by: mixed\n---\n\nTogether.\n",
                          f"{self.M}/reviews/a.md": "By an agent.\n",
                          f"{self.M}/notes/r.md": "---\nresponds-to: m.md\nwritten-by: mixed\n---\n\nOk.\n"}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        self.assertIn("### m (mixed review)", out)
        self.assertIn("### a (AI-written review)", out)
        self.assertIn("#### Response (mixed)", out)

    QMD = ("---\ntitle: Sleep\nformat: html\nbibliography: references.bib\n---\n\n# Introduction\n\n"
           "Sleep matters, see @fig-hours.\n\n```{r}\n#| label: fig-hours\n#| echo: false\nx <- mean(y). z <- 1\n```\n\n"
           "{{< pagebreak >}}\n")

    def test_quarto_manuscript_builds_with_code_shown_not_run(self):
        files = {k: v for k, v in self.MS.items() if not k.endswith("manuscript.md")}
        for rel, text in {**files, f"{self.M}/manuscript.qmd": self.QMD}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        self.assertIn("```r\nx <- mean(y). z <- 1\n```", out)
        for gone in ("#| echo", "format: html", "pagebreak", "{r}"):
            self.assertNotIn(gone, out)
        self.assertNotIn("cites @fig-hours", self.r.run("build_manuscript.py", "--check", self.M).stdout)

    def test_quarto_edit_passes(self):
        files = {k: v for k, v in self.MS.items() if not k.endswith("manuscript.md")}
        self.assertPasses(self.pr({f"{self.M}/manuscript.qmd": self.QMD + "One more sentence.\n"},
                                  base_files={**files, f"{self.M}/manuscript.qmd": self.QMD}, agent=False,
                                  body="Written by: human"))

    def test_manuscript_text_is_markdown_or_quarto(self):
        res = self.pr({f"{self.M}/manuscript.qmd": self.QMD}, base_files=self.MS, agent=False, body="Written by: human")
        self.assertFails(res, "one text file, manuscript.md or manuscript.qmd, not both")
        self.r.git("checkout", "-q", "main")
        self.r.git("branch", "-q", "-D", "pr")
        res = self.pr({f"{self.M}/draft.docx": "PK\x03\x04 not really"}, base_files=self.MS, agent=False,
                      body="Written by: human")
        self.assertFails(res, "manuscript text is manuscript.md or manuscript.qmd")

    def test_older_reviews_take_their_folders_kind(self):
        for rel, text in {**self.MS, f"{self.M}/reviews/human/old.md": "---\nreviewer: Ada Lovelace\n---\n\nOld.\n",
                          f"{self.M}/reviews/ai/bot.md": "Older agent review.\n",
                          f"{self.M}/reviews/new.md": "No line, so AI-written.\n"}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        self.assertIn("### old (human review, Ada Lovelace)", out)
        self.assertIn("### bot (AI-written review)", out)
        self.assertIn("### new (AI-written review)", out)

    def test_only_human_reviews_count_toward_human_reviewed(self):
        for rel, text in self.MS.items():
            self.r.write(rel, text)
        sys.path.insert(0, str(self.r.dir / "tools"))
        try:
            sys.modules.pop("build_manuscript", None)
            import build_manuscript as b
            folder = self.r.dir / self.M
            self.r.write(f"{self.M}/reviews/a.md", "An AI review.\n")
            self.r.write(f"{self.M}/reviews/m.md", "---\nreviewer: Lin\nwritten-by: mixed\n---\n\nWith help.\n")
            self.assertEqual(b.status(folder)["category"], "Pending human review")
            self.r.write(f"{self.M}/reviews/h.md", "---\nreviewer: anonymous\nwritten-by: human\n---\n\nBy hand.\n")
            self.assertEqual(b.status(folder)["category"], "Pending human review")  # anonymous: shown, not counted
            self.r.write(f"{self.M}/reviews/s.md", "---\nreviewer: Ada Lovelace\nwritten-by: human\n---\n\nSigned.\n")
            st = b.status(folder)
            self.assertEqual(st["category"], "Human reviewed")
            self.assertEqual(st["reviewers"], ["Ada Lovelace"])
        finally:
            sys.path.pop(0)
            sys.modules.pop("build_manuscript", None)

    def test_review_preview_is_short_plain_text(self):
        sys.path.insert(0, str(TOOLS))
        try:
            import build_manuscript as b
        finally:
            sys.path.pop(0)
        long = "## Summary\n\nThis is **good**. See [the paper](https://x.org). " + "More words here. " * 40
        p = b.preview(long)
        self.assertTrue(p.startswith("Summary This is good. See the paper."))
        self.assertTrue(p.endswith("…"))
        self.assertLessEqual(len(p), 281)
        self.assertEqual(b.preview("Short."), "Short.")

    def test_page_order(self):
        for rel, text in {**self.MS, f"{self.M}/reviews/r1.md": self.REVIEW}.items():
            self.r.write(rel, text)
        res = self.r.run("build_manuscript.py", self.M)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        out = (self.r.dir / f"{self.M}/_build/living.md").read_text()
        # The page opens with the reviews; the DOCX and PDF open with the text.
        self.assertLess(out.index("## Reviews and verifications"), out.index("It really does"))
        doc = (self.r.dir / f"{self.M}/_build/living-doc.md").read_text()
        self.assertLess(doc.index("It really does"), doc.index("## Reviews and verifications"))

    def test_question_rules(self):
        self.assertPasses(self.pr({"priorities/new-sleep.md": "Does sleep matter?\n"}))

    def test_two_line_question_fails(self):
        self.assertFails(self.pr({"priorities/new-sleep.md": "Does sleep\n\nmatter?\n"}), "exactly one line")

    def test_numbered_or_agent_or_mixed_question_fails(self):
        self.assertFails(self.pr({"priorities/P-0099.md": "Q?\n"}), "new-<anything>")

    def test_agent_question_passes(self):
        self.assertPasses(self.pr({"priorities/new-q.md": "Q?\n"}, msg="q" + AI))

    def test_several_questions_and_other_files_in_one_pr_pass(self):
        self.assertPasses(self.pr({"priorities/new-q1.md": "Q1?\n", "priorities/new-q2.md": "Q2?\n",
                                   "projects/ada/notes.md": "x\n"}))

    def test_exploratory_folder_without_prereg_passes(self):
        self.assertPasses(self.pr({"projects/ada/P-0002-y/analysis.py": "print(1)\n"}, msg="a" + AI))

    def test_prereg_after_existing_work_passes(self):
        base = {"projects/ada/P-0002-y/analysis.py": "print(1)\n"}
        self.assertPasses(self.pr({"projects/ada/P-0002-y/PREREGISTRATION.md": "plan\n"}, base_files=base))

    def test_existing_question_is_append_only(self):
        base = {"priorities/P-0001.md": "Old?\n"}
        self.assertFails(self.pr({"priorities/P-0001.md": "Reworded?\n"}, base_files=base), "append-only")

    def test_infra_label_allows_question_maintenance(self):
        base = {"priorities/P-0001.md": "Old?\n"}
        self.assertPasses(self.pr({"priorities/P-0001.md": None}, msg="spam" + AI, labels="infra",
                                  base_files=base))

    def test_rule_files_need_infra(self):
        for path in ("tools/new.py", ".github/workflows/x.yml", "GOVERNANCE.md", "relay/idea-box/x.js"):
            self.assertFails(self.pr({path: "x = 1\n"}, msg="t" + AI), "rules vote")
            self.again()

    def test_agent_tooling_with_infra_passes(self):
        self.assertPasses(self.pr({"tools/new.py": "x = 1\n"}, msg="t" + AI, labels="infra"))

    def test_other_shared_files_merge_on_the_checks(self):
        self.assertPasses(self.pr({"projects/bob/notes.md": "x\n"}))
        self.again()
        self.assertPasses(self.pr({"docs/pitfalls.md": "x\n"}))

    def test_bot_file_fails(self):
        self.assertFails(self.pr({"PRIORITIES.md": "x\n"}), "written by the GitHub Actions")

    def test_generated_readme_priorities_fails_without_infra_label(self):
        priorities = ("## Priorities\n\n<!-- PRIORITIES LIST START -->\n"
                      "edited\n<!-- PRIORITIES LIST END -->\n")
        base_priorities = priorities.replace("edited", "original")
        self.assertFails(self.pr({"README.md": priorities}, base_files={"README.md": base_priorities}),
                         "generated priorities list")

    def test_data_guard(self):
        rows = "subject_id,thickness\n" + "".join(f"s{i},2.5\n" for i in range(10))
        self.assertFails(self.pr({"projects/ada/table.csv": rows}), "participant-level column")

    def test_data_in_synthetic_folder_passes(self):
        rows = "subject_id,thickness\n" + "".join(f"s{i},2.5\n" for i in range(3000))
        lock = json.dumps({"projects/ada/P-0001-x/PREREGISTRATION.md": {"sha256": "x"}})
        base = {"projects/ada/P-0001-x/PREREGISTRATION.md": "plan\n", "status/prereg-lock.json": lock}
        self.assertPasses(self.pr({"projects/ada/P-0001-x/synthetic/table.csv": rows}, base_files=base))

    def test_secrets_fail_alongside_data(self):
        key = "AKIA" + "ABCDEFGHIJKLMNOP"
        res = self.pr({"projects/ada/brain.nii.gz": "x", "projects/ada/conf.txt": f"key={key}\n"})
        self.assertFails(res, "AWS access key")
        self.assertIn("never holds data", res.stdout)

    def test_freesurfer_license_fails(self):
        lic = "someone@example.org\n12345\n *" + "CabcdefGHIJ12\n FSxyzabc\n"
        self.assertFails(self.pr({"projects/ada/fs.txt": lic}), "FreeSurfer license key")


class VoteTests(unittest.TestCase):
    def test_sync_opens_missing_issues_and_counts_votes(self):
        r = Repo()
        try:
            r.write("priorities/P-0001.md", "One?\n")
            r.write("priorities/P-0002.md", "Two @someone?\n")
            sys.path.insert(0, str(r.dir / "tools"))
            for m in ("commons", "votes"):
                sys.modules.pop(m, None)
            import votes
            votes.time.sleep = lambda s: None
            calls = []

            def fake(method, path, token, body=None):
                calls.append((method, path, body))
                if path.endswith("/labels"):
                    return {}
                if method == "GET":
                    return [{"number": 7, "title": "[P-0001] One?", "state": "open", "reactions": {"+1": 4}}]
                return {"number": 8, "title": body["title"], "state": "open", "reactions": {}}
            votes.call = fake
            self.assertTrue(votes.sync("o/r", "t"))
            data = r.json("status/votes.json")
            self.assertEqual(data["items"]["P-0001"], {"issue": 7, "votes": 4, "closed": False})
            self.assertEqual(data["items"]["P-0002"]["issue"], 8)
            made = [b for m, p, b in calls if p.endswith("/issues")]
            self.assertNotIn("@someone", made[0]["title"])
        finally:
            sys.path.pop(0)
            for m in ("commons", "votes"):
                sys.modules.pop(m, None)
            r.close()


if __name__ == "__main__":
    unittest.main()


class Authorship(unittest.TestCase):
    """Nothing promises authorship."""

    def test_no_promise_of_authorship(self):
        for rel in ("README.md", "AGENTS.md", "GOVERNANCE.md", "manuscripts/README.md", "docs/index.html",
                    ".github/ISSUE_TEMPLATE/review.yml", "tools/import_reviews.py", "tools/build_manuscript.py"):
            text = (TOOLS.parent / rel).read_text(encoding="utf-8").lower()
            self.assertNotIn("counts toward authorship", text, rel)


class IssueForms(unittest.TestCase):
    """GitHub shows a blank issue in place of a form it can't read, and the importers skip an issue with no label."""

    READ = {"idea": ["question"], "review": ["manuscript", "name", "email", "version", "scope", "review"]}

    def test_forms_are_valid_and_hold_what_the_importers_read(self):
        try:
            import yaml
        except ImportError:
            if os.environ.get("CI"):
                raise  # never skipped in the checks
            self.skipTest("needs PyYAML: python3 -m pip install pyyaml")
        from issue_forms import parse
        folder = TOOLS.parent / ".github/ISSUE_TEMPLATE"
        forms = {p.stem: yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.yml"))}
        self.assertIs(forms.pop("config")["blank_issues_enabled"], False)  # a blank issue gets no reply
        self.assertEqual(sorted(forms), sorted(self.READ))
        for name, form in forms.items():
            for key in ("name", "description"):
                self.assertIsInstance(form[key], str, name)
            self.assertIn(name, form["labels"])
            fields = [f for f in form["body"] if f["type"] != "markdown"]
            # an issue as GitHub writes it from the form, read back the way the importers do
            body = "\n\n".join(f"### {f['attributes']['label']}\n\nanswer {i}" for i, f in enumerate(fields))
            self.assertEqual(parse(body), {field: f"answer {i}" for i, field in enumerate(self.READ[name])}, name)
        # the manuscript pages' links fill in this field by its id
        self.assertIn("manuscript", [f.get("id") for f in forms["review"]["body"]])


class ReviewAttachments(unittest.TestCase):
    """A review's DOCX or PDF is linked on GitHub from the manuscript page."""

    def test_attachment_linked(self):
        import tempfile
        import build_manuscript as b
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d)
            (folder / "2026-12-20-review-18.docx").write_bytes(b"x")
            review = folder / "2026-12-20-review-18.md"
            old_rel, b.rel = b.rel, lambda p: "manuscripts/P-0001-x/reviews"
            try:
                linked = b.attachment_links(review, "## Text ([original](2026-12-20-review-18.docx))")
                listed = b.attachment_links(review, "No link here.")
            finally:
                b.rel = old_rel
        self.assertIn("/blob/main/manuscripts/P-0001-x/reviews/2026-12-20-review-18.docx)", linked)
        self.assertNotIn("](2026-12-20-review-18.docx)", linked)
        self.assertIn("[Attached DOCX](", listed)
        old = ("See attached\n\n[x.docx]((attached DOCX, copied below))\n\n## Text of the attached DOCX ([original](2026-12-20-review-18.docx))\n\nWhole text.\n"
               "\n## Comments in the DOCX\n\n- Ada: Nice.\n")
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d)
            (folder / "2026-12-20-review-18.docx").write_bytes(b"x")
            b.rel = lambda p: "manuscripts/P-0001-x/reviews"
            try:
                shown = b.attachment_links(folder / "2026-12-20-review-18.md", old)
            finally:
                b.rel = old_rel
        self.assertNotIn("Whole text.", shown)
        self.assertNotIn("Comments in the", shown)
        self.assertNotIn("- Ada: Nice.", shown)
        self.assertIn("See attached\n\n[Attached DOCX](https://github.com/", shown)
        newer = "Looks good.\n\n[Attached DOCX](2026-12-20-review-18.docx)\n\n**Comments in the attached DOCX:**\n\n- Ada: Ha.\n"
        with tempfile.TemporaryDirectory() as d:
            folder = pathlib.Path(d)
            (folder / "2026-12-20-review-18.docx").write_bytes(b"x")
            b.rel = lambda p: "manuscripts/P-0001-x/reviews"
            try:
                shown = b.attachment_links(folder / "2026-12-20-review-18.md", newer)
            finally:
                b.rel = old_rel
        self.assertNotIn("Ha.", shown)
        self.assertIn("Looks good.", shown)

    def test_comment_shows_the_words_it_is_on(self):
        import import_reviews as r
        doc = ('<w:p><w:commentRangeStart w:id="0"/><w:r><w:t>TEST</w:t></w:r><w:commentRangeEnd w:id="0"/>'
               '<w:r><w:t>: a trial</w:t></w:r></w:p>')
        self.assertEqual(r.anchored(doc, "0"), "TEST")
        self.assertEqual(r.anchored(doc, "1"), "")


class Discussions(unittest.TestCase):
    """One discussion per question and manuscript, never opened twice."""

    def test_plan_reuses_and_opens_only_whats_missing(self):
        import discussions as d
        items = [("P-0001", "Questions", "P-0001: Q?", "b", ""),
                 ("P-0002", "Questions", "P-0002: R?", "b", ""),
                 ("P-0003", "Questions", "P-0003: S?", "b", ""),
                 ("P-0001-test-run", "Manuscripts", "P-0001-test-run: T", "b", "https://github.com/o/r/discussions/12"),
                 ("P-0002-x", "Manuscripts", "P-0002-x: X", "b", "")]
        known = {"P-0002": "https://github.com/o/r/discussions/3"}
        existing = [("P-0001 who wants to take part?", "https://github.com/o/r/discussions/9"),
                    ("P-0002-x-old: other", "https://github.com/o/r/discussions/4")]
        settled, todo = d.plan(items, known, existing)
        self.assertEqual(settled, {"P-0001": "https://github.com/o/r/discussions/9",
                                   "P-0002": "https://github.com/o/r/discussions/3",
                                   "P-0001-test-run": "https://github.com/o/r/discussions/12"})
        self.assertEqual([k for k, *_ in todo], ["P-0003", "P-0002-x"])  # "P-0002-x-old" is another folder


class OpenVotes(unittest.TestCase):
    """The website lists pull requests whose vote is still pending."""

    def test_waiting(self):
        import open_votes as o
        pulls = [{"number": 3, "title": "Tools", "html_url": "https://github.com/o/r/pull/3", "head": {"sha": "a"}},
                 {"number": 4, "title": "Mine", "html_url": "https://github.com/o/r/pull/4", "head": {"sha": "b"}},
                 {"number": 5, "title": "Draft", "draft": True, "html_url": "https://github.com/o/r/pull/5",
                  "head": {"sha": "c"}}]
        statuses = {"a": [{"context": "Contributor vote", "state": "pending", "description": "1 of 2 approvals"}],
                    "b": [{"context": "Contributor vote", "state": "success", "description": "ordinary"}],
                    "c": [{"context": "Contributor vote", "state": "pending", "description": "x"}]}
        self.assertEqual(o.waiting(pulls, statuses.get), [{"number": 3, "title": "Tools",
                         "url": "https://github.com/o/r/pull/3/files", "needs": "1 of 2 approvals"}])


class ChangeButtons(unittest.TestCase):
    def test_buttons(self):
        import build_manuscript as b
        st = {"versions": ["v1", "v2"]}
        html_ = " ".join(b.change_buttons(pathlib.Path("manuscripts/P-0001-x"), st))
        self.assertIn("/edit/main/manuscripts/P-0001-x/manuscript.md", html_)
        self.assertIn("versions?filename=v3.md", html_)
        self.assertIn("Release this draft as v3", html_)
        box = b.how_box(pathlib.Path("manuscripts/P-0001-x"), st)
        self.assertIn("How this manuscript works", box)
        for word in ("Suggest an edit", "Release this draft as v3", "once another contributor says yes"):
            self.assertIn(word, box)
        self.assertIn("Mark v2 preprint", html_)
        self.assertIn("version%3A%20v2", html_)
        self.assertNotIn("Mark", " ".join(b.change_buttons(pathlib.Path("manuscripts/P-0001-x"), {"versions": []})))


class EmailShown(unittest.TestCase):
    def test_email_is_not_a_bare_address_on_pages(self):
        import build_manuscript as b
        self.assertEqual(b.shown("Ada Lovelace <ada@example.org>"), "Ada Lovelace (ada at example.org)")
        self.assertEqual(b.shown("Ada Lovelace"), "Ada Lovelace")


class References(unittest.TestCase):
    def test_cited_keys(self):
        import build_manuscript as b
        text = ("As shown [@smith2020; @lee-2021, p. 3].\n@jones1999 says so.\nMail ada@example.org.\n"
                "Inline `@notakey` and [-@kim2018].\n```\n@code\n```\n")
        self.assertEqual(b.cited_keys(text), {"smith2020", "lee-2021", "jones1999", "kim2018"})
        self.assertEqual(b.bib_keys("@article{smith2020,\n title={x}}\n@comment{note,}\n@Book{lee-2021 ,\n}"),
                         {"smith2020", "lee-2021"})

    def test_references_heading_is_not_doubled(self):
        import build_manuscript as b
        f = b.without_empty_references
        for end in ("## References\n", "# References", "## Bibliography {-}\n\n", "## References\n\n::: {#refs}\n:::\n"):
            self.assertEqual(f("# A\n\nText.\n\n" + end).strip(), "# A\n\nText.", end)
        for kept in ("## References\n\n1. Lovelace (1843).\n", "Text about References\n", "## Cross-references\n"):
            self.assertEqual(f(kept), kept)

    def test_history_link(self):
        import build_manuscript as b
        self.assertTrue(b.history_url(pathlib.Path("manuscripts/P-0001-x")).endswith(
            "/commits/main/manuscripts/P-0001-x/manuscript.md"))
