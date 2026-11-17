"""Hồi quy nạp tài liệu, gói và đồng bộ."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.audit import audit
from tools.ingest_skill import ingest_reference, sanitize_filename
from tools.packs import select_skills
from tools.sync_skills import sync


class UpgradeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="toolkit-upgrade-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / "skills" / "demo"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Test\n---\n", encoding="utf-8")

    def ingest(self, **kwargs: object) -> Path:
        args = dict(root_dir=self.root, skill_name="demo", title="Demo", source_url="https://example.com",
                    summary="Thử", best_practices=[], common_pitfalls=[], code_example="pass")
        args.update(kwargs)
        return ingest_reference(**args)

    def test_preview_and_duplicate_preserve_data(self) -> None:
        entry = self.skill / "SKILL.md"
        before = entry.read_bytes()
        self.assertFalse(self.ingest().exists())
        self.assertEqual(before, entry.read_bytes())
        path = self.ingest(apply=True)
        before = (path.read_bytes(), entry.read_bytes())
        with self.assertRaises(ValueError):
            self.ingest(apply=True, summary="Overwrite")
        self.assertEqual(before, (path.read_bytes(), entry.read_bytes()))

    def test_escape_missing_entry_and_bad_title(self) -> None:
        for name in ("../../outside", "../demo", "demo/sub", "missing"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.ingest(skill_name=name, apply=True)
        for title in ("...", "CON", "NUL"):
            with self.subTest(title=title), self.assertRaises(ValueError):
                sanitize_filename(title)
        (self.skill / "SKILL.md").unlink()
        with self.assertRaises(ValueError):
            self.ingest(apply=True)

    def test_bad_url(self) -> None:
        for url in ("http://example.com", "https://user:pass@example.com", "https://example.com/\n"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.ingest(source_url=url)

    def test_code_span_missing_reference_detected(self) -> None:
        entry = self.skill / "SKILL.md"
        entry.write_text(entry.read_text(encoding="utf-8") +
                         "\x60references/missing.md\x60\n", encoding="utf-8")
        self.assertTrue(any("missing.md" in e for e in audit(self.root)["errors"]))

    def test_pack_includes_core_and_rejects_missing(self) -> None:
        (self.root / "packs.json").write_text(json.dumps({"schema_version": 1, "packs": {
            "core": ["demo"], "ai": ["missing"]}}), encoding="utf-8")
        self.assertEqual(select_skills(self.root, ["core"]), {"demo"})
        with self.assertRaises(ValueError):
            select_skills(self.root, ["ai"])

    def test_selected_sync_and_lock(self) -> None:
        other = self.root / "skills/other"
        other.mkdir()
        (other / "SKILL.md").write_text(
            "---\nname: other\ndescription: Test\n---\n", encoding="utf-8")
        target = self.root / "target"
        sync(self.root, target, True, {"demo"})
        self.assertFalse((target / "other").exists())
        (target / ".thao-sync.lock").write_text("other", encoding="utf-8")
        with self.assertRaises(ValueError):
            sync(self.root, target, True, {"demo"})

    def test_failed_sync_restores_previous_files(self) -> None:
        target = self.root / "target"
        sync(self.root, target, True)
        before = (target / "demo/SKILL.md").read_bytes()
        (self.skill / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Updated\n---\n", encoding="utf-8")
        import tools.sync_skills as module
        original = module.os.replace
        calls = 0
        def fail_second(source: Path, destination: Path) -> None:
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("Simulated write failure")
            original(source, destination)
        with patch.object(module.os, "replace", side_effect=fail_second), self.assertRaises(OSError):
            sync(self.root, target, True)
        self.assertEqual(before, (target / "demo/SKILL.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
