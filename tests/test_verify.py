import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from agent_dispatch_verify.spec import Round, Task, load_spec
from agent_dispatch_verify.verify import delivery_rate, verify_round


class VerifyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_round(self, tasks):
        return verify_round(Round("t", tasks), self.root)

    def test_delivered(self):
        (self.root / "a.md").write_text("x" * 100)
        [r] = self.run_round([Task("a", "a.md", min_bytes=50, claimed_done=True)])
        self.assertEqual(r.status, "delivered")

    def test_false_completion(self):
        [r] = self.run_round([Task("a", "a.md", claimed_done=True)])
        self.assertEqual(r.status, "false_completion")

    def test_missing_without_claim(self):
        [r] = self.run_round([Task("a", "a.md")])
        self.assertEqual(r.status, "missing_output")

    def test_outdated_content_caught(self):
        (self.root / "a.md").write_text("old model notes " * 10)
        [r] = self.run_round([Task("a", "a.md", must_contain=["YOLO26"], claimed_done=True)])
        self.assertEqual(r.status, "false_completion")

    def test_operator_failure_class(self):
        [r] = self.run_round([Task("a", "a.md", failure="quota")])
        self.assertEqual(r.status, "quota")

    def test_delivery_rate(self):
        (self.root / "a.md").write_text("x" * 100)
        results = self.run_round([Task("a", "a.md"), Task("b", "b.md", claimed_done=True)])
        self.assertEqual(delivery_rate(results), (1, 2, 50.0))

    def test_spec_rejects_credentials(self):
        spec = self.root / "tasks.json"
        spec.write_text('{"tasks": [{"agent": "a", "output": "a.md", "api_key": "x"}]}')
        with self.assertRaises(ValueError):
            load_spec(spec)


if __name__ == "__main__":
    unittest.main()
