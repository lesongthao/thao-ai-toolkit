"""Kiểm thử đơn vị cho các nâng cấp Thao AI Toolkit v2.2.0 (AST, Diff/Search, Quant ML, Eval Gate, Curate)."""

from __future__ import annotations

import csv
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import diff_impact  # noqa: E402
import memory_store  # noqa: E402
import repo_graph  # noqa: E402
import toolkit_mcp  # noqa: E402


def _load_script(rel_path: str, mod_name: str) -> Any:
    """Nạp mô-đun script nội bộ theo đường dẫn tuyệt đối."""
    spec = importlib.util.spec_from_file_location(mod_name, ROOT / rel_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Không nạp được script: {rel_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ml_bundle_audit = _load_script("skills/super-quant-ml/scripts/ml_bundle_audit.py", "ml_bundle_audit")
eval_gate = _load_script("skills/super-ai-rag-eval/scripts/eval_gate.py", "eval_gate")


def _write_csv(path: Path, fieldnames: list[str], rows: list[list[Any]]) -> None:
    """Ghi dữ liệu kiểm thử ra tệp CSV UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(fieldnames)
        writer.writerows(rows)


def _git_available() -> bool:
    """Kiểm tra máy hiện tại có cài git để chạy test diff hay không."""
    return shutil.which("git") is not None


class RepoGraphAndDiffTests(unittest.TestCase):
    """Kiểm thử nâng cấp phân tích AST Python/TS và phân tích tác động Git diff."""

    def test_parse_python_fastapi_and_tool_decorators(self) -> None:
        """Trích xuất được decorator route FastAPI và @tool trong chữ ký hàm Python."""
        src = (
            "from fastapi import APIRouter\n"
            "router = APIRouter()\n\n"
            "@router.post('/predict', status_code=200)\n"
            "async def create_prediction(payload: dict) -> dict:\n"
            "    return {'ok': True}\n\n"
            "@tool\n"
            "def fetch_quote(ticker: str) -> str:\n"
            "    return ticker\n"
        )
        _, syms = repo_graph.parse_python(src)
        by_name = {s["name"]: s for s in syms}
        self.assertIn("create_prediction", by_name)
        self.assertIn("fetch_quote", by_name)
        self.assertIn("POST", str(by_name["create_prediction"]["sig"]).upper())
        self.assertIn("/predict", str(by_name["create_prediction"]["sig"]))
        self.assertIn("tool", str(by_name["fetch_quote"]["sig"]).lower())

    def test_parse_typescript_arrow_component_and_class_span(self) -> None:
        """Nhận diện đúng component React.FC arrow và biên dòng Lstart-Lend của class TS."""
        ts_code = (
            "import React from 'react';\n"
            "export const MetricCard: React.FC<{ val: number }> = ({ val }) => {\n"
            "  return <div>{val}</div>;\n"
            "};\n\n"
            "export class MarketAnalyzer {\n"
            "  private scale: number = 1;\n"
            "  public analyzeSignal(symbol: string): number {\n"
            "    return symbol.length * this.scale;\n"
            "  }\n"
            "  helperTick(): void {\n"
            "    return;\n"
            "  }\n"
            "}\n"
        )
        _, syms = repo_graph.parse_generic(ts_code, ".tsx")
        by_name = {s["name"]: s for s in syms}
        self.assertIn("MetricCard", by_name)
        self.assertTrue(by_name["MetricCard"]["public"])
        self.assertIn("MarketAnalyzer", by_name)
        cls_sym = by_name["MarketAnalyzer"]
        self.assertGreater(int(cls_sym["end"]), int(cls_sym["start"]) + 3)

    def test_diff_impact_search_and_mcp_modes(self) -> None:
        """Kiểm tra blast radius diff, tìm secret trên dòng +, search và MCP repo_map."""
        if not _git_available():
            self.skipTest("Không có git trên PATH")
        with tempfile.TemporaryDirectory() as tmp_dir:
            repo = Path(tmp_dir)
            (repo / "core.py").write_text("def compute_score(x: int) -> int:\n    return x + 1\n", encoding="utf-8")
            (repo / "service.py").write_text("import core\n\ndef run() -> int:\n    return core.compute_score(5)\n", encoding="utf-8")
            for args in (
                ["git", "init"],
                ["git", "config", "user.email", "tester@example.com"],
                ["git", "config", "user.name", "Tester"],
                ["git", "add", "."],
                ["git", "commit", "-m", "init"],
            ):
                subprocess.run(args, cwd=repo, check=True, capture_output=True, text=True)

            clean = diff_impact.analyze_diff_impact(repo)
            self.assertTrue(clean["ok"])
            self.assertEqual(clean["changed_count"], 0)
            self.assertTrue(clean["report_text"].strip())

            (repo / "core.py").write_text("def compute_score(x: int) -> int:\n    return x + 2\n", encoding="utf-8")
            dirty_clean = diff_impact.analyze_diff_impact(repo)
            self.assertTrue(dirty_clean["ok"])
            self.assertGreaterEqual(dirty_clean["changed_count"], 1)
            self.assertIn("service.py", dirty_clean["blast_radius"])
            touched = [sym for item in dirty_clean["files"] for sym in item.get("symbols", [])]
            self.assertIn("compute_score", touched)

            search_res = diff_impact.compact_code_search(repo, "compute_score")
            self.assertTrue(search_res["ok"])
            self.assertGreaterEqual(search_res["count"], 1)

            rpc_diff_ok = toolkit_mcp.handle_rpc({
                "jsonrpc": "2.0", "id": 11, "method": "tools/call",
                "params": {"name": "repo_map", "arguments": {"workspace_dir": str(repo), "mode": "diff"}},
            })
            self.assertIsNotNone(rpc_diff_ok)
            self.assertFalse(rpc_diff_ok["result"]["isError"])

            fake_token = "sk-" + "AbCdEfGhIjKlMnOpQrStUvWxYz123456"
            (repo / "core.py").write_text(
                f"def compute_score(x: int) -> int:\n    _k = '{fake_token}'\n    return x + 2\n",
                encoding="utf-8",
            )
            dirty = diff_impact.analyze_diff_impact(repo)
            self.assertFalse(dirty["ok"])
            self.assertIn("core.py", dirty["secrets_in_diff"])

            rpc_diff_secret = toolkit_mcp.handle_rpc({
                "jsonrpc": "2.0", "id": 12, "method": "tools/call",
                "params": {"name": "repo_map", "arguments": {"workspace_dir": str(repo), "mode": "diff"}},
            })
            self.assertIsNotNone(rpc_diff_secret)
            self.assertTrue(rpc_diff_secret["result"]["isError"])

            rpc_search = toolkit_mcp.handle_rpc({
                "jsonrpc": "2.0", "id": 13, "method": "tools/call",
                "params": {"name": "repo_map", "arguments": {"workspace_dir": str(repo), "mode": "search", "focus": "compute_score"}},
            })
            self.assertIsNotNone(rpc_search)
            self.assertFalse(rpc_search["result"]["isError"])


class QuantMlAndEvalGateTests(unittest.TestCase):
    """Kiểm thử script ml_bundle_audit.py và eval_gate.py bằng dữ liệu tổng hợp chuẩn hóa."""

    def test_ml_split_clean_and_leakage_detection(self) -> None:
        """Phát hiện chính xác rò rỉ nhóm (clip_id) và rò rỉ thời gian tương lai."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            clean_csv = root / "clean.csv"
            _write_csv(
                clean_csv,
                ["split", "clip_id", "timestamp", "label"],
                [["train", "c1", "1", "0"], ["train", "c2", "2", "1"], ["val", "c3", "3", "0"], ["test", "c4", "4", "1"]],
            )
            ok_res = ml_bundle_audit.audit_splits(clean_csv, "split", "clip_id", "timestamp", "label")
            self.assertTrue(ok_res["ok"])

            leak_group = root / "leak_group.csv"
            _write_csv(
                leak_group,
                ["split", "clip_id", "timestamp"],
                [["train", "c1", "1"], ["val", "c1", "2"]],
            )
            grp_res = ml_bundle_audit.audit_splits(leak_group, "split", "clip_id", "timestamp")
            self.assertFalse(grp_res["ok"])
            self.assertTrue(any("clip_id" in err for err in grp_res["errors"]))

            leak_time = root / "leak_time.csv"
            _write_csv(
                leak_time,
                ["split", "clip_id", "timestamp"],
                [["train", "c1", "10"], ["val", "c2", "5"]],
            )
            tm_res = ml_bundle_audit.audit_splits(leak_time, "split", "clip_id", "timestamp")
            self.assertFalse(tm_res["ok"])
            self.assertTrue(any("val" in err for err in tm_res["errors"]))

    def test_ml_bundle_integrity_env_and_workspace_match(self) -> None:
        """Chặn gói ZIP chứa .env hoặc sai lệch hash với thư mục workspace gốc."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            ws = root / "ws"
            ws.mkdir()
            (ws / "train.py").write_text("print('ok')\n", encoding="utf-8")

            good_zip = root / "bundle_ok.zip"
            with zipfile.ZipFile(good_zip, "w") as zf:
                zf.write(ws / "train.py", arcname="train.py")

            ok_res = ml_bundle_audit.audit_bundle(good_zip, workspace_dir=ws)
            self.assertTrue(ok_res["ok"])
            self.assertEqual(ok_res["mismatches"], [])

            (ws / "train.py").write_text("print('changed')\n", encoding="utf-8")
            drift_res = ml_bundle_audit.audit_bundle(good_zip, workspace_dir=ws)
            self.assertFalse(drift_res["ok"])
            self.assertIn("train.py", drift_res["mismatches"])

            bad_zip = root / "bundle_secret.zip"
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr(".env", "SECRET=123\n")
            sec_res = ml_bundle_audit.audit_bundle(bad_zip)
            self.assertFalse(sec_res["ok"])
            self.assertTrue(any(".env" in err for err in sec_res["errors"]))

    def test_eval_gate_dataset_bootstrap_and_kappa(self) -> None:
        """Chặn lượt chạy giả lập mock/tokens=0 và tính đúng Bootstrap CI + Cohen's Kappa."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            good_ds = root / "ds_good.csv"
            _write_csv(
                good_ds,
                ["id", "type", "tokens", "answer"],
                [["q1", "hard", "120", "Phản hồi thật 1"], ["q2", "normal", "95", "Phản hồi thật 2"]],
            )
            self.assertTrue(eval_gate.audit_dataset_and_runs(good_ds)["ok"])

            mock_ds = root / "ds_mock.csv"
            _write_csv(
                mock_ds,
                ["id", "type", "tokens", "answer"],
                [["q1", "hard", "0", "Trả lời khi tokens bằng 0"], ["q1", "hard", "50", "[MOCK] trùng ID"]],
            )
            bad_res = eval_gate.audit_dataset_and_runs(mock_ds)
            self.assertFalse(bad_res["ok"])
            self.assertGreaterEqual(bad_res["mock_rows"], 1)

            run_a = root / "run_a.csv"
            run_b = root / "run_b.csv"
            rows_a = [[f"id_{i}", "1" if i < 4 else "0"] for i in range(20)]
            rows_b = [[f"id_{i}", "1" if i < 18 else "0"] for i in range(20)]
            _write_csv(run_a, ["id", "pass"], rows_a)
            _write_csv(run_b, ["id", "pass"], rows_b)
            cmp_res = eval_gate.compare_runs_bootstrap(run_a, run_b, n_resamples=1000, seed=7)
            self.assertTrue(cmp_res["ok"])
            self.assertEqual(cmp_res["paired_n"], 20)
            self.assertTrue(cmp_res["significant_improvement"])
            self.assertGreater(cmp_res["delta_b_minus_a"], 0.5)

            cal_csv = root / "judge.csv"
            cal_rows = [["1" if i % 2 == 0 else "0", "1" if i % 2 == 0 else "0"] for i in range(20)]
            cal_rows[0][1] = "0"
            _write_csv(cal_csv, ["human", "judge"], cal_rows)
            kappa_res = eval_gate.compute_cohens_kappa(cal_csv)
            self.assertTrue(kappa_res["calibrated"])
            self.assertGreaterEqual(kappa_res["kappa"], 0.6)


class MemoryCurateTests(unittest.TestCase):
    """Kiểm thử dọn dẹp bàn giao dư thừa có từ khóa nằm giữa tiêu đề."""

    def test_curate_memories_supersedes_mid_title_handoffs(self) -> None:
        """Giữ lại handoff mới nhất và lưu trữ các ghi chú tiếp nhận bàn giao cũ."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            db_path = root / "memory.db"
            proj = root / "demo_proj"
            proj.mkdir()

            memory_store.save_memory(
                project_dir=proj,
                kind="decision",
                title="Ghi chú Tiếp nhận bàn giao phiên trước",
                body="Cần dọn bản này khi đã có bàn giao mới.",
                db_path=db_path,
            )
            latest = memory_store.save_handoff(
                project_dir=proj,
                summary="Đã hoàn thành v2.2.",
                next_steps="Chạy kiểm thử.",
                db_path=db_path,
            )

            dry = memory_store.curate_memories(proj, apply=False, db_path=db_path)
            self.assertTrue(dry["ok"])
            self.assertEqual(dry["kept_handoff_id"], latest["id"])
            self.assertGreaterEqual(len(dry["candidates"]), 1)
            self.assertEqual(dry["superseded_count"], 0)

            applied = memory_store.curate_memories(proj, apply=True, db_path=db_path)
            self.assertTrue(applied["ok"])
            self.assertGreaterEqual(applied["superseded_count"], 1)

            again = memory_store.curate_memories(proj, apply=True, db_path=db_path)
            self.assertEqual(again["superseded_count"], 0)


if __name__ == "__main__":
    unittest.main()
