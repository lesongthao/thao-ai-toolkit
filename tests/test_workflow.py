"""Workflow dùng agent mô phỏng; kiểm tra bằng subprocess thật, không gọi AI."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.task_config import load_task
from tools.workflow_engine import review_decision, run_checks, run_workflow


class WorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="toolkit-workflow-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "task.md").write_text("Create hello.py only", encoding="utf-8")
        self.config = dict(schema_version=1, id="DEMO", task="task.md",
                           write_paths=["hello.py"], checks=[["python", "-c", "pass"]],
                           max_rounds=2, timeout=30)
        self.save()

    def save(self) -> None:
        (self.root / "config.json").write_text(json.dumps(self.config), encoding="utf-8")

    def test_contract_rejects_escape_private_and_self_modification(self) -> None:
        for path in ("../escape", "/absolute", ".env", ".git/config", "C:/file", "task.md"):
            self.config["write_paths"] = [path]
            self.save()
            with self.subTest(path=path), self.assertRaises(ValueError):
                load_task(self.root, "config.json")

    def test_contract_rejects_shell_and_bad_limits(self) -> None:
        for key, value in (("checks", ["python -c pass"]), ("max_rounds", 100), ("timeout", True)):
            old = dict(self.config)
            self.config[key] = value
            self.save()
            with self.subTest(key=key), self.assertRaises(ValueError):
                load_task(self.root, "config.json")
            self.config = old

    def test_directory_scope_cannot_cover_contract(self) -> None:
        (self.root / "tasks").mkdir()
        self.config["write_paths"] = ["tasks/"]
        (self.root / "tasks/config.json").write_text(json.dumps(self.config), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_task(self.root, "tasks/config.json")

    def test_review_requires_valid_approval(self) -> None:
        self.assertTrue(review_decision('{"decision":"approved","findings":[]}'))
        for text in ("Looks good", "[]", '{"decision":"approved","findings":["bug"]}'):
            self.assertFalse(review_decision(text))

    def simulated(self, artifact: bool = True, outside: bool = False,
                  decision: bool = True, fail_plan: bool = False) -> dict:
        task = load_task(self.root, "config.json")
        def turn(root: Path, task: dict, run: Path, phase: str,
                 contexts: list[str], round_number: int) -> tuple[bool, Path]:
            folder = run / f"{round_number}-{phase}"
            folder.mkdir()
            response = folder / "response.md"
            if phase == "implement" and artifact:
                (root / ("outside.py" if outside else "hello.py")).write_text(
                    "value = 42\n", encoding="utf-8")
            response.write_text('{"decision":"approved","findings":[]}' if decision
                                else "Need revision", encoding="utf-8")
            return not (fail_plan and phase == "plan"), response
        with patch("tools.workflow_engine.agent_turn", side_effect=turn):
            return run_workflow(self.root, task, self.root / ".runs/demo")

    def test_success_requires_artifact_and_actual_checks(self) -> None:
        result = self.simulated()
        self.assertEqual(result["state"], "DONE")
        self.assertTrue(result["verified"])
        self.assertTrue((self.root / ".runs/demo/1-checks/check-0.json").is_file())

    def test_no_artifact_is_not_done(self) -> None:
        self.assertEqual(self.simulated(artifact=False)["state"], "NO_ARTIFACT")

    def test_scope_violation_preserves_evidence(self) -> None:
        result = self.simulated(outside=True)
        self.assertEqual(result["state"], "SCOPE_VIOLATION")
        self.assertFalse(result["verified"])
        self.assertTrue((self.root / "outside.py").exists())

    def test_model_failure(self) -> None:
        self.assertEqual(self.simulated(fail_plan=True)["state"], "BLOCKED")

    def test_review_limit(self) -> None:
        result = self.simulated(decision=False)
        self.assertEqual(result["state"], "NEEDS_REVIEW")
        self.assertEqual(result["rounds"], 2)
        self.assertFalse(result["verified"])

    def test_failed_check_blocks_done(self) -> None:
        self.config["checks"] = [["python", "-c", "raise SystemExit(7)"]]
        self.save()
        self.assertEqual(self.simulated()["state"], "CHECKS_FAILED")

    def test_subprocess_exit_code_is_recorded(self) -> None:
        run = self.root / "checks"
        run.mkdir()
        self.assertFalse(run_checks(self.root, [["python", "-c", "raise SystemExit(4)"]], run, 30))
        result = json.loads((run / "check-0.json").read_text(encoding="utf-8"))
        self.assertEqual(result["exit_code"], 4)


if __name__ == "__main__":
    unittest.main()
