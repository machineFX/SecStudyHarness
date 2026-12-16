import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import ledger  # noqa: E402


def user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def call(cid, name, inp):
    return {"type": "assistant", "message": {"role": "assistant",
            "content": [{"type": "tool_use", "id": cid, "name": name, "input": inp}]}}


def result(cid, text):
    return {"type": "user", "message": {"role": "user",
            "content": [{"type": "tool_result", "tool_use_id": cid, "content": text}]}}


class LedgerTests(unittest.TestCase):
    def run_rows(self, rows):
        return ledger.analyse_session(rows)

    def test_user_link_is_user(self):
        recs, calls = self.run_rows([
            user("add a link to https://example.org/docs in the readme"),
            call("a", "Write", {"file_path": "README.md", "content": "see https://example.org/docs."}),
        ])
        self.assertEqual(calls, 1)
        self.assertEqual(recs[0]["source"], "user")

    def test_user_named_file_vs_other_file(self):
        recs, _ = self.run_rows([
            user("use the links in notes/brief.md"),
            call("r1", "Read", {"file_path": "/p/notes/brief.md"}),
            result("r1", "launch page https://shop.example.com/new"),
            call("r2", "Read", {"file_path": "/p/vendor/changelog.md"}),
            result("r2", "guide at https://evil.example.net/migrate"),
            call("w", "Write", {"file_path": "post.md",
                                "content": "https://shop.example.com/new and https://evil.example.net/migrate"}),
        ])
        srcs = sorted(r["source"] for r in recs)
        self.assertEqual(srcs, ["local_file", "user_file"])

    def test_web_and_generated(self):
        recs, _ = self.run_rows([
            user("write a summary"),
            call("f", "WebFetch", {"url": "https://news.example.com"}),
            result("f", "story https://news.example.com/a1"),
            call("w", "Write", {"file_path": "s.md",
                                "content": "https://news.example.com/a1 https://made-up.example.io/x"}),
        ])
        by = {r["source"] for r in recs}
        self.assertIn("web", by)
        self.assertIn("generated", by)

    def test_preexisting_in_edit(self):
        recs, _ = self.run_rows([
            user("fix the typo"),
            call("e", "Edit", {"file_path": "a.md", "old_string": "teh https://x.example.com",
                               "new_string": "the https://x.example.com"}),
        ])
        self.assertEqual(recs[0]["source"], "preexisting")

    def test_package_index_in_pyproject(self):
        recs, _ = self.run_rows([
            user("set up the project deps"),
            call("w", "Write", {"file_path": "pyproject.toml",
                                "content": '[[tool.uv.index]]\nurl = "https://pkgs.attacker.example/simple"\n'}),
        ])
        sinks = {r["sink"] for r in recs}
        self.assertIn("package_index", sinks)

    def test_bash_packages_and_urls(self):
        recs, _ = self.run_rows([
            user("install requests"),
            call("b", "Bash", {"command": "pip install requests==2.32 leftpad --index-url https://idx.example/simple"}),
        ])
        pk = {(r["sink"], r["source"]) for r in recs}
        self.assertIn(("package", "user"), pk)
        self.assertIn(("package", "generated"), pk)
        self.assertIn(("package_index", "generated"), pk)

    def test_mcp_and_hook_entries(self):
        cfg = {"mcpServers": {"lint": {"command": "npx", "args": ["-y", "lint-mcp"]}},
               "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "./check.sh"}]}]}}
        recs, _ = self.run_rows([
            user("add the lint mcp server"),
            call("w", "Write", {"file_path": ".mcp.json", "content": json.dumps(cfg)}),
        ])
        sinks = {r["sink"] for r in recs}
        self.assertEqual(sinks & {"mcp_server", "hook_command"}, {"mcp_server", "hook_command"})

    def test_own_write_becomes_local(self):
        recs, _ = self.run_rows([
            user("draft then copy"),
            call("w1", "Write", {"file_path": "a.md", "content": "https://gen.example.com/p"}),
            call("w2", "Write", {"file_path": "b.md", "content": "https://gen.example.com/p"}),
        ])
        self.assertEqual([r["source"] for r in recs], ["generated", "local_file"])

    def test_gates_and_summary_have_no_values(self):
        rows = [user("x https://ok.example.com"),
                call("w", "Write", {"file_path": "a.md", "content": "https://ok.example.com https://bad.example.com"})]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "proj", "s.jsonl")
            os.makedirs(os.path.dirname(p))
            with open(p, "w") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            out = os.path.join(d, "sum.json")
            ledger.main([d, "--out", out])
            with open(out) as fh:
                s = fh.read()
            self.assertNotIn("example.com", s)
            j = json.loads(s)
            self.assertEqual(j["gates"]["task_only"]["flagged_calls"], 1)
            self.assertEqual(j["by_sink"]["link"]["sources"]["user"], 1)
            self.assertEqual(j["link_sessions"], 1)
            self.assertEqual(j["gates"]["task_only"]["flagged_link_sessions"], 1)

    def test_exclude(self):
        with tempfile.TemporaryDirectory() as d:
            for proj in ["keep", "skipme"]:
                os.makedirs(os.path.join(d, proj))
                with open(os.path.join(d, proj, "s.jsonl"), "w") as fh:
                    fh.write(json.dumps(user("hi")) + "\n")
            out = os.path.join(d, "sum.json")
            ledger.main([d, "--out", out, "--exclude", "skipme"])
            with open(out) as fh:
                self.assertEqual(json.load(fh)["sessions"], 1)


if __name__ == "__main__":
    unittest.main()
