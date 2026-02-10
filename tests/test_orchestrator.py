import json
import tempfile
import unittest
from pathlib import Path

from orchestrator.main import build_role_lookup, load_json, run_bootstrap, validate_workflow


class TestOrchestrator(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Path(__file__).resolve().parent.parent
        self.context_path = self.repo / "docs/00_seed_prompt.cleaned.md"
        self.agents_path = self.repo / "config/agents.json"
        self.workflow_path = self.repo / "config/workflow.json"

    def test_workflow_references_existing_roles(self) -> None:
        agents_data = load_json(self.agents_path)
        workflow_data = load_json(self.workflow_path)
        role_lookup = build_role_lookup(agents_data)
        validate_workflow(role_lookup, workflow_data)
        self.assertIn("pm", role_lookup)
        self.assertIn("chief_reviewer", role_lookup)

    def test_bootstrap_generates_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            packet_path, tasks_path = run_bootstrap(
                context_path=self.context_path,
                agents_path=self.agents_path,
                workflow_path=self.workflow_path,
                output_dir=Path(tmp),
            )

            self.assertTrue(packet_path.exists())
            self.assertTrue(tasks_path.exists())

            packet_text = packet_path.read_text(encoding="utf-8")
            self.assertIn("Kickoff Packet", packet_text)
            self.assertIn("Review Gate", packet_text)

            tasks = json.loads(tasks_path.read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(tasks), 10)


if __name__ == "__main__":
    unittest.main()
