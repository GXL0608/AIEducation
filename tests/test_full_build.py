import tempfile
import unittest
from pathlib import Path

from orchestrator.full_build import generate_full_pack


class TestFullBuild(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(__file__).resolve().parent.parent

    def test_generate_full_pack(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            files = generate_full_pack(
                agents_path=self.repo / "config/agents.json",
                workflow_path=self.repo / "config/workflow.json",
                out_dir=Path(tmp),
            )
            self.assertGreaterEqual(len(files), 12)
            self.assertTrue((Path(tmp) / "pm.md").exists())
            self.assertTrue((Path(tmp) / "phase_summary.md").exists())


if __name__ == "__main__":
    unittest.main()
