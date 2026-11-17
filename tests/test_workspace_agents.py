"""Quy trình dùng chung phải giữ model, quyền và cwd độc lập từng dự án."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.agent_exchange import cli_command, execute, find_cli, parse_antigravity
from tools.workflow_engine import run_checks


class WorkspaceAgentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="shared-agents-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.projects = [self.base / "project-one", self.base / "different-project"]
        for root in self.projects:
            root.mkdir()
        self.exe = self.base / "fake-agent.exe"
        self.exe.write_bytes(b"not executed")

    @staticmethod
    def option(command, name):
        return command[command.index(name) + 1]

    def command(self, agent, mode, root):
        with patch("tools.agent_exchange.find_cli", return_value=self.exe):
            return cli_command(agent, mode, root, root / ".runs/turn", 120)

    def test_pinned_models_are_identical_across_project_roots(self):
        for agent, expected in (("codex", "gpt-6.1-sol"),
                                ("antigravity", "gemini-3.8-flash-high")):
            models = []
            for root in self.projects:
                # A target project's similarly named profile must not override the toolkit.
                profile = root / "profiles/agent-defaults.json"
                profile.parent.mkdir(exist_ok=True)
                profile.write_text('{"codex_model":"wrong-project-model"}', encoding="utf-8")
                argv = self.command(agent, "review", root)
                models.append(self.option(argv, "--model"))
            self.assertEqual(models, [expected, expected])

    def test_codex_plan_and_review_pin_high_reasoning_read_only(self):
        for mode in ("plan", "review"):
            for root in self.projects:
                with self.subTest(mode=mode, root=root.name):
                    argv = self.command("codex", mode, root)
                    self.assertEqual(self.option(argv, "-C"), str(root))
                    self.assertEqual(self.option(argv, "--sandbox"), "read-only")
                    config_values = [argv[i + 1] for i, value in enumerate(argv)
                                     if value in {"-c", "--config"}]
                    self.assertTrue(any(value.replace('"', "").replace("'", "") ==
                                        "model_reasoning_effort=high" for value in config_values))
                    self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", argv)

    def test_antigravity_implementation_accepts_edits_inside_sandbox(self):
        for root in self.projects:
            argv = self.command("antigravity", "implement", root)
            self.assertEqual(self.option(argv, "--mode"), "accept-edits")
            self.assertEqual(self.option(argv, "--model"), "gemini-3.8-flash-high")
            self.assertEqual(self.option(argv, "--effort"), "high")
            self.assertIn("--sandbox", argv)
            self.assertNotIn("--dangerously-skip-permissions", argv)
            self.assertNotIn("auto", argv)

    def test_localappdata_cli_is_found_without_path_entry(self):
        local = self.base / "Local AppData"
        executable = local / "agy/bin/agy.exe"
        executable.parent.mkdir(parents=True)
        executable.write_bytes(b"fake native CLI")
        with patch.dict(os.environ, {"LOCALAPPDATA": str(local)}), \
                patch("tools.agent_exchange.shutil.which", return_value=None):
            self.assertEqual(find_cli("antigravity"), executable)

    def test_final_denied_actions_rejects_apparent_success(self):
        for denied in ([{"tool": "write_file", "reason": "not permitted"}], 1,
                       {"command": "blocked"}):
            final = {"status": "SUCCESS", "response": "I finished",
                     "denied_actions": denied}
            output = json.dumps({"event": "result", "result": final})
            with self.subTest(denied=denied):
                self.assertFalse(parse_antigravity(output, "", 0)["ok"])
        final["denied_actions"] = []
        output = json.dumps({"event": "result", "result": final})
        self.assertTrue(parse_antigravity(output, "", 0)["ok"])

    def test_execute_child_inherits_guard_and_target_project_cwd(self):
        for root in self.projects:
            run = root / ".runs/test-execute"
            script = ("import json,os,pathlib; "
                      "pathlib.Path('.runs/test-execute/response.md').write_text("
                      "json.dumps({'cwd':os.getcwd(),'guard':os.environ.get('AGENT_WORKFLOW_ACTIVE')}),"
                      "encoding='utf-8')")
            result = execute(root, [sys.executable, "-c", script], "test only", "codex", run, 30)
            self.assertTrue(result["ok"])
            response = json.loads((run / "response.md").read_text(encoding="utf-8"))
            self.assertEqual(Path(response["cwd"]), root)
            self.assertEqual(response["guard"], "1")

    def test_nested_workflow_is_blocked_before_loading_task(self):
        from tools import workflow
        with patch.dict(os.environ, {"AGENT_WORKFLOW_ACTIVE": "1"}), \
                patch("tools.workflow.load_task") as load, \
                patch("builtins.print"):
            status = workflow.main(["--root", str(self.projects[0]),
                                    "--task-json", "absent.json", "--execute"])
        self.assertNotEqual(status, 0)
        load.assert_not_called()

    def test_checks_write_only_to_each_target_project_cwd(self):
        for root in self.projects:
            run = root / ".runs/checks"
            run.mkdir(parents=True)
            script = ("from pathlib import Path; "
                      "Path('check-marker.txt').write_text(Path.cwd().name,encoding='utf-8')")
            self.assertTrue(run_checks(root, [["python", "-c", script]], run, 30))
            self.assertEqual((root / "check-marker.txt").read_text(encoding="utf-8"), root.name)
        self.assertFalse((self.base / "check-marker.txt").exists())

    def test_codex_cmd_uses_node_entrypoint_with_literal_arguments(self):
        from tools.cli_defaults import resolve_argv
        wrapper = self.base / "codex.cmd"
        wrapper.write_text("@echo off", encoding="utf-8")
        script = self.base / "node_modules/@openai/codex/bin/codex.js"
        script.parent.mkdir(parents=True)
        script.write_text("// test fixture", encoding="utf-8")
        node = self.base / "node.exe"
        node.write_bytes(b"fake native runtime")

        def lookup(name):
            if name in {"node", "node.exe"}:
                return str(node)
            return str(wrapper) if name == str(wrapper) else None

        literal = "quoted & value | $(do-not-execute)"
        with patch("tools.cli_defaults.shutil.which", side_effect=lookup):
            argv = resolve_argv([str(wrapper), literal])
        self.assertEqual(argv, [str(node), str(script), literal])
        self.assertNotIn("cmd.exe", argv)

    def test_unknown_shell_wrapper_is_rejected(self):
        from tools.cli_defaults import resolve_argv
        wrapper = self.base / "other.cmd"
        wrapper.write_text("@echo off", encoding="utf-8")
        with self.assertRaises(ValueError):
            resolve_argv([str(wrapper), "& do-not-execute"])

    def task_fixture(self, check_cwd):
        root = self.projects[0]
        (root / "src").mkdir(exist_ok=True)
        (root / "task.md").write_text("Create hello.py and run tests in src", encoding="utf-8")
        task = {"schema_version": 1, "id": "CWD", "task": "task.md",
                "write_paths": ["hello.py", "src/check-marker.txt"], "check_cwd": check_cwd,
                "checks": [["python", "-c", "from pathlib import Path; "
                            "assert Path.cwd().name == 'src'; "
                            "Path('check-marker.txt').write_text('OK',encoding='utf-8')"]],
                "max_rounds": 1, "timeout": 30}
        (root / "task.json").write_text(json.dumps(task), encoding="utf-8")
        return root

    def test_check_cwd_cannot_escape_project(self):
        from tools.task_config import load_task
        for cwd in ("..", "src/../..", str(self.base), "missing"):
            with self.subTest(cwd=cwd):
                root = self.task_fixture(cwd)
                with self.assertRaises(ValueError):
                    load_task(root, "task.json")

    def test_workflow_checks_run_in_configured_project_subdirectory(self):
        from tools.task_config import load_task
        from tools.workflow_engine import run_workflow
        root = self.task_fixture("src")
        task = load_task(root, "task.json")

        def turn(project, specification, run, phase, contexts, number):
            directory = run / f"{number}-{phase}"
            directory.mkdir()
            response = directory / "response.md"
            response.write_text('{"decision":"approved","findings":[]}', encoding="utf-8")
            if phase == "implement":
                (project / "hello.py").write_text("value = 1\n", encoding="utf-8")
            return True, response

        with patch("tools.workflow_engine.agent_turn", side_effect=turn):
            result = run_workflow(root, task, root / ".runs/cwd-workflow")
        self.assertEqual(result["state"], "DONE")
        self.assertTrue(result["verified"])
        self.assertEqual((root / "src/check-marker.txt").read_text(encoding="utf-8"), "OK")
        self.assertFalse((root / "check-marker.txt").exists())


if __name__ == "__main__":
    unittest.main()
