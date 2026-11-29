"""Kiểm tra hành vi có rủi ro ghi đè dữ liệu trong thư mục tạm cô lập."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.audit import audit
from tools.sync_skills import MANIFEST, sync


class ToolkitTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="thao-toolkit-test-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "toolkit"
        self.skill = self.root / "skills" / "thao-demo"
        self.skill.mkdir(parents=True)
        self.markdown = self.skill / "SKILL.md"
        self.markdown.write_text(
            "---\nname: thao-demo\ndescription: Hướng dẫn thử nghiệm.\n---\n\n"
            "Đọc [tham khảo](references/guide.md).\n", encoding="utf-8")
        refs = self.skill / "references"
        refs.mkdir()
        (refs / "guide.md").write_text("Tài liệu mẫu\n", encoding="utf-8")
        self.target = self.base / "project" / ".agents" / "skills"
        registry = {"schema_version": 1, "checked_on": "2026-11-14", "sources": [{
            "id": "example", "title": "Example source", "url": "https://example.com/docs",
            "kind": "documentation", "license": "Reference only", "revision": "2026-11-14",
        }]}
        (self.root / "sources.json").write_text(json.dumps(registry), encoding="utf-8")

    def state(self) -> dict[str, bytes]:
        return {p.relative_to(self.base).as_posix(): p.read_bytes()
                for p in self.base.rglob("*") if p.is_file()}

    def test_generated_run_transcripts_are_not_source_documents(self) -> None:
        log = self.root / ".runs" / "job" / "prompt.md"
        log.parent.mkdir(parents=True)
        log.write_text("[copied link](missing.md)", encoding="utf-8")
        self.assertTrue(audit(self.root)["ok"])
        nested = self.skill / ".runs" / "bad.py"
        nested.parent.mkdir()
        nested.write_text("invalid python !!!", encoding="utf-8")
        self.assertFalse(audit(self.root)["ok"])

    def test_dry_run_does_not_create_target_or_change_files(self) -> None:
        before = self.state()
        report = sync(self.root, self.target)
        self.assertEqual(report["mode"], "dry-run")
        self.assertTrue(report["actions"])
        self.assertEqual(before, self.state())
        self.assertFalse(self.target.exists())

    def test_successful_sync_is_idempotent(self) -> None:
        first = sync(self.root, self.target, apply=True)
        copied = self.target / "thao-demo" / "SKILL.md"
        self.assertEqual(copied.read_bytes(), self.markdown.read_bytes())
        self.assertEqual(first["files_changed"], 3)
        before = self.state()
        repeat = sync(self.root, self.target, apply=True)
        self.assertEqual(repeat["actions"], [])
        self.assertEqual(before, self.state())

    def test_unmanaged_skill_is_not_overwritten(self) -> None:
        folder = self.target / "thao-demo"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text("Tài liệu riêng", encoding="utf-8")
        before = self.state()
        with self.assertRaisesRegex(ValueError, "không được manifest quản lý"):
            sync(self.root, self.target, apply=True)
        self.assertEqual(before, self.state())

    def test_local_modification_rejects_all_writes(self) -> None:
        sync(self.root, self.target, apply=True)
        copy = self.target / "thao-demo" / "SKILL.md"
        copy.write_text("Thay đổi riêng của người dùng", encoding="utf-8")
        (self.skill / "extra.md").write_text("Tệp mới", encoding="utf-8")
        before = self.state()
        with self.assertRaisesRegex(ValueError, "sửa/xóa cục bộ"):
            sync(self.root, self.target, apply=True)
        self.assertEqual(before, self.state())

    def test_source_update_and_unrelated_file_are_preserved(self) -> None:
        sync(self.root, self.target, apply=True)
        unrelated = self.target / "notes.txt"
        unrelated.write_text("Ghi chú riêng", encoding="utf-8")
        added = self.target / "thao-demo" / "personal.txt"
        added.write_text("Không quản lý", encoding="utf-8")
        self.markdown.write_text(self.markdown.read_text(encoding="utf-8") + "\nCập nhật.\n",
                                 encoding="utf-8")
        report = sync(self.root, self.target, apply=True)
        self.assertEqual(report["files_changed"], 2)
        self.assertEqual(unrelated.read_text(encoding="utf-8"), "Ghi chú riêng")
        self.assertEqual(added.read_text(encoding="utf-8"), "Không quản lý")

    def test_no_prune_when_source_file_removed(self) -> None:
        sync(self.root, self.target, apply=True)
        self.markdown.write_text("---\nname: thao-demo\ndescription: Test.\n---\n", encoding="utf-8")
        (self.skill / "references" / "guide.md").unlink()
        sync(self.root, self.target, apply=True)
        self.assertTrue((self.target / "thao-demo" / "references" / "guide.md").is_file())

    def test_source_new_file_cannot_replace_unmanaged_file(self) -> None:
        sync(self.root, self.target, apply=True)
        (self.target / "thao-demo" / "new.md").write_text("Local", encoding="utf-8")
        (self.skill / "new.md").write_text("Source", encoding="utf-8")
        before = self.state()
        with self.assertRaisesRegex(ValueError, "không được manifest quản lý"):
            sync(self.root, self.target, apply=True)
        self.assertEqual(before, self.state())

    def test_deleted_managed_file_requires_explicit_resolution(self) -> None:
        sync(self.root, self.target, apply=True)
        (self.target / "thao-demo" / "SKILL.md").unlink()
        with self.assertRaisesRegex(ValueError, "sửa/xóa cục bộ"):
            sync(self.root, self.target, apply=True)

    def test_overlap_rejected(self) -> None:
        for target in (self.root, self.skill / "nested", self.root / "skills"):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "lồng nhau"):
                sync(self.root, target, apply=True)

    def test_manifest_path_escape_rejected(self) -> None:
        self.target.mkdir(parents=True)
        bad = {"schema_version": 1, "skills": {"thao-demo": {"../../escape": "a" * 64}}}
        (self.target / MANIFEST).write_text(json.dumps(bad), encoding="utf-8")
        before = self.state()
        with self.assertRaisesRegex(ValueError, "đường dẫn"):
            sync(self.root, self.target, apply=True)
        self.assertEqual(before, self.state())

    def test_skill_link_escape_rejected(self) -> None:
        outside = self.root / "outside.md"
        outside.write_text("Đúng bên trong root, sai bên ngoài skill", encoding="utf-8")
        self.markdown.write_text(self.markdown.read_text(encoding="utf-8") +
                                 "\n[Thoát](../../outside.md)\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "link thoát"):
            sync(self.root, self.target, apply=True)
        self.assertFalse(self.target.exists())

    def test_source_symlink_rejected(self) -> None:
        outside = self.base / "outside.txt"
        outside.write_text("Riêng tư", encoding="utf-8")
        try:
            (self.skill / "bad.txt").symlink_to(outside)
        except OSError:
            # Máy không có quyền symlink: kiểm chứng nhánh bảo vệ bằng loại tệp giả lập.
            candidate = self.skill / "bad.txt"
            candidate.touch()
            original = Path.is_symlink
            self.enterContext(patch.object(Path, "is_symlink", lambda path: path == candidate or original(path)))
        with self.assertRaisesRegex(ValueError, "symlink"):
            sync(self.root, self.target, apply=True)
        self.assertFalse(self.target.exists())

    def test_target_symlink_rejected(self) -> None:
        self.target.parent.mkdir(parents=True)
        outside = self.base / "outside"
        outside.mkdir()
        try:
            self.target.symlink_to(outside, target_is_directory=True)
        except OSError:
            self.target.mkdir()
            original = Path.is_symlink
            self.enterContext(patch.object(Path, "is_symlink", lambda path: path == self.target or original(path)))
        with self.assertRaisesRegex(ValueError, "symlink"):
            sync(self.root, self.target, apply=True)
        self.assertEqual(list(outside.iterdir()), [])

    def test_symlink_guard_preflight_without_os_privilege(self) -> None:
        suspicious = self.skill / "references" / "guide.md"
        original = Path.is_symlink

        def is_symlink(path: Path) -> bool:
            return path == suspicious or original(path)

        before = self.state()
        with patch.object(Path, "is_symlink", is_symlink):
            with self.assertRaisesRegex(ValueError, "symlink"):
                sync(self.root, self.target, apply=True)
        self.assertEqual(before, self.state())

    def test_file_uri_escape_rejected(self) -> None:
        outside = self.base / "private.md"
        outside.write_text("Private", encoding="utf-8")
        self.markdown.write_text(self.markdown.read_text(encoding="utf-8") +
                                 f"\n[File URI]({outside.as_uri()})\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "link thoát"):
            sync(self.root, self.target, apply=True)

    def test_valid_audit(self) -> None:
        result = audit(self.root)
        self.assertTrue(result["ok"], result["errors"])
        self.assertEqual(result["skills"], ["thao-demo"])

    def test_upgrade_backups_are_not_source_documents(self) -> None:
        backup = self.root / ".upgrade-backups" / "previous"
        backup.mkdir(parents=True)
        (backup / "old.md").write_text("[old](missing.md)", encoding="utf-8")
        (backup / "old.py").write_text("invalid python !!!", encoding="utf-8")
        self.assertTrue(audit(self.root)["ok"])
        nested = self.skill / ".upgrade-backups"
        nested.mkdir()
        (nested / "bad.py").write_text("invalid python !!!", encoding="utf-8")
        self.assertFalse(audit(self.root)["ok"])

    def test_malformed_skill_rejected(self) -> None:
        self.markdown.write_text("Không có frontmatter", encoding="utf-8")
        result = audit(self.root)
        self.assertFalse(result["ok"])
        self.assertTrue(any("frontmatter" in error for error in result["errors"]))

    def test_missing_link_and_python_syntax_rejected(self) -> None:
        (self.skill / "broken.py").write_text("def broken(\n", encoding="utf-8")
        (self.skill / "references" / "guide.md").unlink()
        errors = audit(self.root)["errors"]
        self.assertTrue(any("link không tồn tại" in error for error in errors))
        self.assertTrue(any("broken.py" in error for error in errors))

    def test_audit_line_limit(self) -> None:
        (self.root / "medium.py").write_text("# line\n" * 420, encoding="utf-8")
        tests_dir = self.root / "tests"
        tests_dir.mkdir(exist_ok=True)
        (tests_dir / "test_big.py").write_text("# line\n" * 620, encoding="utf-8")
        ok_report = audit(self.root)
        self.assertTrue(ok_report["ok"], ok_report["errors"])
        self.assertTrue(any("400 dòng" in w for w in ok_report["warnings"]))

        (self.root / "long.py").write_text("# line\n" * 601, encoding="utf-8")
        self.assertTrue(any("600 dòng" in error for error in audit(self.root)["errors"]))

    def test_missing_vendor_license_rejected(self) -> None:
        path = self.root / "sources.json"
        registry = json.loads(path.read_text(encoding="utf-8"))
        registry["sources"][0]["license_file"] = "vendor/LICENSE"
        path.write_text(json.dumps(registry), encoding="utf-8")
        self.assertTrue(any("license_file" in error for error in audit(self.root)["errors"]))

    def test_missing_registry_field_rejected(self) -> None:
        path = self.root / "sources.json"
        registry = json.loads(path.read_text(encoding="utf-8"))
        del registry["sources"][0]["license"]
        path.write_text(json.dumps(registry), encoding="utf-8")
        self.assertTrue(any("thiếu license" in error for error in audit(self.root)["errors"]))


if __name__ == "__main__":
    unittest.main()
