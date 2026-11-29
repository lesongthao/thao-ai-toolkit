"""Bộ sinh tệp mẫu cho dự án `concierge-demo` (Web UI `showcase-concierge` + Python stdlib server)."""

from __future__ import annotations

from pathlib import Path

try:
    from .templates_concierge_web import APP_JS, EXTRA_CSS, build_index_html
except ImportError:
    from templates_concierge_web import APP_JS, EXTRA_CSS, build_index_html

_ASSETS_CSS = Path(__file__).resolve().parents[1] / "skills" / "super-frontend-ui" / "assets" / "showcase-concierge.css"

_SERVER_PY = '''"""Máy chủ Web UI cục bộ thuần Python stdlib cho dự án concierge-demo."""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

WEB_DIR = Path(__file__).resolve().parent / "web"
_MIMES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8"}
_EXEC_LOCK = threading.Lock()
MAX_BODY_BYTES = 16 * 1024


class StrictThreadingHTTPServer(ThreadingHTTPServer):
    """Chặn bind đè cổng đang có tiến trình khác sử dụng trên Windows."""

    allow_reuse_address = False


def resolve_web_file(raw_path: str) -> tuple[Path, str] | None:
    """Ánh xạ đường dẫn URL an toàn sang tệp tĩnh trong thư mục `web/`, chặn Path Traversal."""
    rel = "index.html" if raw_path in ("/", "/index.html") else raw_path.lstrip("/")
    if not rel or "/" in rel or "\\\\" in rel or ".." in rel:
        return None
    target = (WEB_DIR / rel).resolve()
    mime = _MIMES.get(target.suffix.lower())
    if not mime or target.parent != WEB_DIR.resolve() or not target.is_file():
        return None
    return target, mime


def handle_plan_request(text: str, budget_vnd: int, mode: str) -> dict[str, Any]:
    """Xử lý yêu cầu mẫu theo quy tắc tất định để minh họa luồng Timeline, Chi phí và Trace."""
    t0 = time.perf_counter()
    with _EXEC_LOCK:
        steps = [
            {"slot": "09:00 đến 10:30", "title": "Khảo sát và chốt mục tiêu ưu tiên", "tag": "Khởi động", "note": f"Xử lý theo chế độ {mode} cho yêu cầu: {text[:120]}"},
            {"slot": "10:45 đến 12:00", "title": "Thực thi tác vụ trọng tâm và kiểm chứng", "tag": "Kiểm định", "note": "Đối chiếu ràng buộc ngân sách và thời gian thực tế."},
        ]
        elapsed = round(time.perf_counter() - t0, 4)
    return {
        "ok": True,
        "summary": f"Đã tạo đề xuất {len(steps)} bước",
        "steps": steps,
        "cost": {"total_vnd": budget_vnd, "base_vnd": int(budget_vnd * 0.8), "buffer_vnd": budget_vnd - int(budget_vnd * 0.8), "mode": mode},
        "trace": {"model": "rule-engine (0 token)", "tool_calls": 2, "elapsed_s": elapsed},
    }


class DemoHandler(BaseHTTPRequestHandler):
    """Bộ xử lý HTTP phục vụ giao diện Web UI và API JSON `/api/health`, `/api/plan`."""

    def _send(self, code: int, ctype: str, data: bytes) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, code: int, payload: dict[str, Any]) -> None:
        self._send(code, "application/json; charset=utf-8", json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            self._send_json(200, {"ok": True})
            return
        resolved = resolve_web_file(path)
        if not resolved:
            self._send_json(404, {"error": "Không tìm thấy đường dẫn yêu cầu."})
            return
        target, mime = resolved
        self._send(200, mime, target.read_bytes())

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != "/api/plan":
            self._send_json(404, {"error": "Không tìm thấy API endpoint."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8") if 0 < length <= MAX_BODY_BYTES else ""
            payload = json.loads(raw)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "Dữ liệu JSON gửi lên không hợp lệ hoặc vượt 16KB."})
            return
        text = str(payload.get("text", "")).strip() if isinstance(payload, dict) else ""
        if not text:
            self._send_json(400, {"error": "Vui lòng nhập nội dung yêu cầu trước khi gửi."})
            return
        budget = int(payload.get("budget_vnd") or 2000000)
        mode = str(payload.get("mode") or "Tiêu chuẩn")
        self._send_json(200, handle_plan_request(text, budget, mode))

    def log_message(self, fmt: str, *args: Any) -> None:
        if os.environ.get("DEMO_HTTP_LOG") == "1":
            super().log_message(fmt, *args)


def create_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    """Khởi tạo server trên cổng mặc định hoặc chuyển sang cổng rảnh nếu bị chiếm."""
    try:
        return StrictThreadingHTTPServer((host, port), DemoHandler)
    except OSError:
        if port != 0:
            return StrictThreadingHTTPServer((host, 0), DemoHandler)
        raise


def main(argv: list[str] | None = None) -> int:
    """Khởi chạy Web UI demo cục bộ."""
    args = sys.argv[1:] if argv is None else argv
    srv = create_server()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    print(f"Web UI đang chạy tại: {url}")
    if "--no-browser" not in args:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\\nĐã dừng máy chủ.")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

_TEST_SERVER_PY = '''"""Kiểm thử offline cho máy chủ HTTP và các endpoint của dự án concierge-demo."""

from __future__ import annotations

import json
import threading
import unittest
from urllib import error as urlerror
from urllib import request as urlrequest

import server


class ConciergeDemoServerTest(unittest.TestCase):
    """Kiểm tra GET /, /styles.css, /api/health, POST /api/plan và chặn Path Traversal."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.srv = server.create_server("127.0.0.1", 0)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        cls.thread = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.thread.join(timeout=2)

    def test_health_and_html(self) -> None:
        with urlrequest.urlopen(f"{self.base}/api/health", timeout=3) as resp:
            self.assertEqual(resp.status, 200)
            self.assertTrue(json.loads(resp.read().decode("utf-8"))["ok"])
        with urlrequest.urlopen(f"{self.base}/", timeout=3) as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("/styles.css", html)
            self.assertIn("/app.js", html)
        with urlrequest.urlopen(f"{self.base}/app.js", timeout=3) as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn("/api/plan", resp.read().decode("utf-8"))

    def test_plan_and_validation(self) -> None:
        body = json.dumps({"text": "Lập kế hoạch 1 ngày", "budget_vnd": 3000000}).encode("utf-8")
        req = urlrequest.Request(f"{self.base}/api/plan", data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urlrequest.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        self.assertTrue(data["ok"])
        self.assertEqual(len(data["steps"]), 2)

        with self.assertRaises(urlerror.HTTPError) as ctx:
            urlrequest.urlopen(f"{self.base}/../server.py", timeout=3)
        self.assertEqual(ctx.exception.code, 404)
'''


def build_concierge_demo_files(title: str, common_files: dict[str, str]) -> dict[str, str]:
    """Sinh trọn bộ tệp nguồn sạch chuẩn `showcase-concierge` cho mẫu `concierge-demo`."""
    css_base = _ASSETS_CSS.read_text(encoding="utf-8") if _ASSETS_CSS.is_file() else ""
    files = dict(common_files)
    files["server.py"] = _SERVER_PY
    files["web/styles.css"] = css_base.rstrip() + "\n" + EXTRA_CSS.lstrip()
    files["web/index.html"] = build_index_html(title)
    files["web/app.js"] = APP_JS
    files["tests/test_server.py"] = _TEST_SERVER_PY
    return files
