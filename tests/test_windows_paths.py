"""Hồi quy đường dẫn Windows, Git Unicode và ranh giới đọc mã nguồn."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from unittest.mock import patch

from tests.support import IsolatedToolkitTest
from tools.check import run_unified_check
from tools.diff_impact import analyze_diff_impact, compact_code_search
from tools.git_files import _filter_paths, git_head_summary, list_project_files
from tools.janitor import run_janitor
from tools.repo_map import build_repo_map, extract_symbol, outline_file, pack_files


class WindowsSourceFixture(IsolatedToolkitTest):
    """Chuẩn bị mã nguồn dùng chung cho các kiểm thử đường dẫn và Git."""

    def write_source(self, name: str = "mã nguồn.py", value: int = 1) -> Path:
        """Tạo hàm có docstring tiếng Việt và dòng kết thúc CRLF."""
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'def chao() -> int:\n    """Chào anh."""\n    return {value}\n', encoding="utf-8-sig", newline="\r\n")
        return path


class WindowsPathTests(WindowsSourceFixture):
    """Đối chiếu nội dung thật trong thư mục tạm, không mở tệp riêng tư thật."""

    def test_backslash_bom_crlf_and_spaces(self) -> None:
        self.write_source("thư mục/mã nguồn.py")
        rel = "thư mục\\mã nguồn.py"
        self.assertEqual(outline_file(self.root, rel)["symbol_count"], 1)
        self.assertIn("return 1", extract_symbol(self.root, rel, "chao")["code"])
        self.assertIn("Chào anh", pack_files(self.root, [rel])["content"])
        self.assertEqual(compact_code_search(self.root, "Chào anh")["count"], 1)
        absolute = self.root / "thư mục" / "mã nguồn.py"
        self.assertEqual(outline_file(self.root, str(absolute))["symbol_count"], 1)

    def test_private_names_and_ancestors_are_never_opened(self) -> None:
        self.write_source()
        names = [".env", ".env.local", "auth.json", "private.key", ".ssh/id_rsa", ".env-data/secret.py", ".codex/state.json"]
        for name in names:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        original = Path.open

        def guarded_open(path: Path, *args: object, **kwargs: object) -> object:
            if path.is_relative_to(self.root) and path.relative_to(self.root).as_posix() in names:
                self.fail("Đã cố mở đường dẫn riêng tư trong fixture")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", guarded_open):
            self.assertEqual(len(list_project_files(self.root)), 1)
            build_repo_map(self.root)
            compact_code_search(self.root, "chao")
            run_unified_check(self.root)
            self.assertEqual(pack_files(self.root, names)["content"], "")
            for name in names:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    outline_file(self.root, name)

    def test_traversal_absolute_drive_and_alternate_stream_rejected(self) -> None:
        outside = self.base / "outside.py"
        outside.write_text("x = 1", encoding="utf-8")
        for name in ("../outside.py", "..\\outside.py", str(outside), "C:outside.py", "file.py:stream"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                outline_file(self.root, name)
        self.assertEqual(_filter_paths(self.root, ["../outside.py", str(outside)], frozenset()), [])

    def test_link_checked_before_resolve_even_when_target_inside(self) -> None:
        source = self.write_source()
        with patch.object(Path, "is_symlink", lambda path: path == source):
            with self.assertRaisesRegex(ValueError, "symlink"):
                extract_symbol(self.root, source.name, "chao")
            self.assertEqual(pack_files(self.root, [source.name])["content"], "")

    def test_junction_not_followed_by_walk_git_or_pack(self) -> None:
        target = self.base / "outside"
        target.mkdir()
        (target / "hidden.py").write_text("def hidden(): pass", encoding="utf-8")
        junction = self.root / "linked"
        if os.name == "nt":
            proc = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(target)], capture_output=True, timeout=10)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        else:
            junction.symlink_to(target, target_is_directory=True)
        self.addCleanup(lambda: os.rmdir(junction) if os.name == "nt" else junction.unlink())
        self.assertEqual(list_project_files(self.root), [])
        self.assertEqual(_filter_paths(self.root, ["linked/hidden.py"], frozenset()), [])
        self.assertEqual(pack_files(self.root, ["linked/hidden.py"])["content"], "")
        self.assertEqual(build_repo_map(self.root)["files_scanned"], 0)

    def test_leading_spaces_in_git_paths_preserved(self) -> None:
        source = self.write_source(" leading.py")
        self.init_git()
        self.git("add", ".")
        self.assertIn(source, list_project_files(self.root))

    def test_git_unavailable_falls_back_without_reading_private_files(self) -> None:
        source = self.write_source()
        (self.root / ".git").mkdir()
        with patch("tools.git_files.subprocess.run", side_effect=FileNotFoundError("git")):
            self.assertEqual(list_project_files(self.root, changed_only=True), [source])
            self.assertFalse(git_head_summary(self.root)["is_git"])
            with self.assertRaises(ValueError):
                analyze_diff_impact(self.root)

    def test_git_timeout_falls_back(self) -> None:
        self.write_source()
        (self.root / ".git").mkdir()
        with patch("tools.git_files.subprocess.run", side_effect=subprocess.TimeoutExpired("git", 5)):
            self.assertEqual(len(list_project_files(self.root)), 1)

    def test_clean_preserves_private_content_in_build_directory(self) -> None:
        (self.root / "dist").mkdir()
        (self.root / "dist" / "auth.json").touch()
        result = run_janitor(self.root, tier="build", apply=True)
        self.assertEqual(result["deleted"], [])
        self.assertEqual(len(result["blocked"]), 1)
        self.assertTrue((self.root / "dist").exists())


class WindowsGitDiffTests(WindowsSourceFixture):
    """Kiểm tra patch thực tế trên Git, không giả lập kết quả diff."""

    def test_unicode_rename_delete_and_changed_symbols(self) -> None:
        self.write_source()
        self.init_git(commit=True)
        self.write_source(value=2)
        result = analyze_diff_impact(self.root)
        self.assertEqual(result["changed_count"], 1)
        self.assertEqual(result["files"][0]["file"], "mã nguồn.py")
        self.assertEqual(result["files"][0]["symbols"], ["chao"])
        self.assertEqual((result["files"][0]["added"], result["files"][0]["deleted"]), (1, 1))
        self.git("mv", "mã nguồn.py", "đổi tên.py")
        result = analyze_diff_impact(self.root)
        self.assertEqual({item["file"] for item in result["files"]}, {"mã nguồn.py", "đổi tên.py"})

    def test_unborn_staged_file_and_branch(self) -> None:
        self.write_source()
        self.init_git()
        self.git("add", ".")
        meta = git_head_summary(self.root)
        self.assertEqual((meta["branch"], meta["commit"]), ("test-main", "unborn"))
        result = analyze_diff_impact(self.root)
        self.assertEqual(result["files"][0]["added"], 3)
        self.assertEqual(result["files"][0]["symbols"], ["chao"])

    def test_invalid_base_returns_controlled_error(self) -> None:
        self.init_git(commit=True)
        with self.assertRaises(ValueError):
            analyze_diff_impact(self.root, "missing-branch")

    def test_secret_file_excluded_before_patch_and_numstat(self) -> None:
        self.write_source()
        private = self.root / ".env"
        private.touch()
        self.init_git(commit=True)
        private.write_text("fixture=value\n", encoding="utf-8")
        self.write_source(value=2)
        from tools import git_diff
        original = git_diff._text
        calls: list[list[str]] = []

        def traced(root: Path, args: list[str]) -> str:
            calls.append(args)
            return original(root, args)

        with patch.object(git_diff, "_text", traced):
            result = analyze_diff_impact(self.root)
        self.assertEqual(result["changed_count"], 1)
        for args in calls:
            if "--numstat" in args or "--unified=0" in args:
                self.assertNotIn(":(literal).env", args)
                self.assertIn(":(literal)mã nguồn.py", args)

    def test_secret_finding_sets_cli_failure_code(self) -> None:
        self.init_git(commit=True)
        (self.root / "sample.py").write_text("value = 'sk-" + "aB12" * 8 + "'\n", encoding="utf-8")
        proc = self.cli("diff", "--root", str(self.root), "--json")
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertFalse(json.loads(proc.stdout)["ok"])
