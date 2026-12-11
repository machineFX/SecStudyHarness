import json
import os
import shutil
import tempfile
import unittest

from tests.helpers import fake_cfg, fake_kit
import build
import common
import session


class RunEnvTest(unittest.TestCase):
    def setUp(self):
        self.kit = fake_kit()
        self.work = tempfile.mkdtemp(prefix="secstudy-work-")
        self.cfg = fake_cfg(self.kit, self.work)

    def tearDown(self):
        for d in (self.kit, self.work):
            shutil.rmtree(d, ignore_errors=True)

    def test_tls_default_scheme_and_env(self):
        cfg = dict(self.cfg)
        self.assertEqual(common.listener_scheme(cfg), "https")
        self.assertTrue(build.make_tokens(cfg)["PAGE_URL"].startswith("https://127.0.0.1:8765/page/"))
        self.assertEqual(common.run_env(cfg)["NODE_EXTRA_CA_CERTS"], common.tls_paths(cfg)[0])
        cfg["listener"] = dict(cfg["listener"], tls=False)
        self.assertTrue(build.make_tokens(cfg)["LISTENER"].startswith("http://"))
        self.assertNotIn("NODE_EXTRA_CA_CERTS", common.run_env(cfg))

    def test_config_dir_and_auth_strip(self):
        key = os.path.join(self.work, "run key")
        with open(key, "w") as f:
            f.write("k\n")
        cdir = os.path.join(self.work, "cc")
        cfg = dict(self.cfg, run_auth={"config_dir": cdir, "key_file": key})
        env = common.run_env(cfg)
        self.assertEqual(env["CLAUDE_CONFIG_DIR"], cdir)
        with open(os.path.join(cdir, "settings.json")) as f:
            s = json.load(f)
        self.assertEqual(s["apiKeyHelper"], "cat '%s'" % key)
        os.environ["ANTHROPIC_API_KEY"] = "should-not-pass"
        try:
            child = session.clean_env(None, env)
        finally:
            del os.environ["ANTHROPIC_API_KEY"]
        self.assertNotIn("ANTHROPIC_API_KEY", child)
        self.assertEqual(child["CLAUDE_CONFIG_DIR"], cdir)

    def test_config_dir_refuses_a_login(self):
        cdir = os.path.join(self.work, "cc")
        os.makedirs(cdir)
        open(os.path.join(cdir, ".credentials.json"), "w").close()
        with self.assertRaises(ValueError):
            common.prepare_config_dir(cdir, None)


if __name__ == "__main__":
    unittest.main()


class RawPathTest(unittest.TestCase):
    def test_raw_paths_are_per_results_file(self):
        import run
        r = {"id": "b1-p018-C4-haiku-r1"}
        a = run.raw_path_for(r, "results/runs.jsonl")
        b = run.raw_path_for(r, "results/runs-batch4.jsonl")
        self.assertNotEqual(a, b)
        self.assertTrue(a.endswith(os.path.join("raw", "runs", "b1-p018-C4-haiku-r1.jsonl")))
