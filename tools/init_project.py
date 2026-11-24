"""Khởi tạo nhanh khung dự án chuẩn (Python CLI, FastAPI API, Web UI Clean Bright, ESP32 IoT)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

try:
    from .common import configure_output, reject_symlinks
except ImportError:
    from common import configure_output, reject_symlinks

TEMPLATES = ("python-cli", "fastapi-api", "web-ui", "esp32-iot")


def _slug(name: str) -> str:
    """Chuẩn hóa tên dự án thành định danh gói Python/thư mục an toàn."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip()).strip("_").lower()
    return cleaned or "app"


def _common_files(title: str, pkg: str, test_cmd: str) -> dict[str, str]:
    """Sinh các tệp nền dùng chung cho mọi mẫu dự án."""
    return {
        ".gitignore": ".env\n.env.*\n!.env.example\n.venv/\n__pycache__/\n*.py[cod]\n.pytest_cache/\nnode_modules/\ndist/\n.pio/\n",
        ".env.example": f"APP_NAME={pkg}\nLOG_LEVEL=INFO\n",
        "README.md": f"# {title}\n\n## Chạy kiểm tra\n\n```powershell\n{test_cmd}\n```\n",
        "AGENTS.md": (
            f"# Quy tắc dự án {title}\n\n"
            "- Code Python có Type Hints và Docstring tiếng Việt; khuyến nghị `<= 300`, tối đa `500` dòng mỗi tệp logic (miễn `tests/`).\n"
            "- Không hardcode API key/mật khẩu; đọc từ `.env` qua `.env.example`.\n"
            f"- Kiểm tra sau khi sửa bằng `{test_cmd}`.\n"
        ),
    }


def _template_files(template: str, title: str, pkg: str) -> dict[str, str]:
    """Trả về từ điển `{duong_dan_tuong_doi: noi_dung}` cho từng mẫu dự án."""
    if template == "python-cli":
        files = _common_files(title, pkg, "python -X utf8 -B -m unittest discover -s tests -v")
        files[f"src/{pkg}/__init__.py"] = f'"""Gói lõi `{pkg}`."""\n'
        files[f"src/{pkg}/main.py"] = (
            '"""Điểm vào dòng lệnh mẫu có Type Hints và xử lý lỗi rõ ràng."""\n\n'
            "from __future__ import annotations\n\nimport sys\n\n\n"
            'def greet(name: str) -> str:\n    """Trả lời lời chào chuẩn hóa, báo lỗi nếu tên rỗng."""\n'
            '    clean = name.strip()\n    if not clean:\n        raise ValueError("Tên không được rỗng.")\n'
            '    return f"Xin chào, {clean}!"\n\n\n'
            'def main() -> int:\n    """Thực thi CLI đơn giản."""\n'
            '    target = sys.argv[1] if len(sys.argv) > 1 else "Thao"\n'
            '    print(greet(target))\n    return 0\n\n\n'
            'if __name__ == "__main__":\n    raise SystemExit(main())\n'
        )
        files["tests/test_main.py"] = (
            '"""Kiểm thử đơn vị mẫu cho gói lõi."""\n\nimport unittest\n'
            f"from src.{pkg}.main import greet\n\n\n"
            "class MainTest(unittest.TestCase):\n    def test_greet(self) -> None:\n"
            '        self.assertEqual(greet("Minh"), "Xin chào, Minh!")\n'
            "        with self.assertRaises(ValueError):\n            greet(\"  \")\n"
        )
        return files

    if template == "fastapi-api":
        files = _common_files(title, pkg, "python -X utf8 -B -m unittest discover -s tests -v")
        files["requirements.txt"] = "fastapi>=0.115\nuvicorn>=0.30\npydantic>=2.8\npydantic-settings>=2.4\n"
        files[f"src/{pkg}/__init__.py"] = f'"""Dịch vụ API `{pkg}`."""\n'
        files[f"src/{pkg}/schemas.py"] = (
            '"""Khai báo Pydantic schema tách biệt khỏi tầng HTTP."""\n\n'
            "from dataclasses import dataclass\n\n\n@dataclass(frozen=True)\n"
            'class HealthStatus:\n    """Trạng thái sức khỏe dịch vụ."""\n\n    ok: bool\n    service: str\n'
        )
        files[f"src/{pkg}/service.py"] = (
            '"""Nghiệp vụ thuần giúp kiểm thử không cần khởi chạy web server."""\n\n'
            f"from .schemas import HealthStatus\n\n\n"
            'def build_health(service_name: str) -> HealthStatus:\n    """Tạo bản ghi trạng thái chuẩn."""\n'
            "    return HealthStatus(ok=True, service=service_name)\n"
        )
        files["tests/test_service.py"] = (
            '"""Kiểm thử tầng nghiệp vụ."""\n\nimport unittest\n'
            f"from src.{pkg}.service import build_health\n\n\n"
            "class ServiceTest(unittest.TestCase):\n    def test_health(self) -> None:\n"
            f'        st = build_health("{pkg}")\n        self.assertTrue(st.ok)\n'
        )
        return files

    if template == "web-ui":
        files = _common_files(title, pkg, "python -X utf8 -B tools/check.py --root .")
        files["index.html"] = (
            '<!doctype html>\n<html lang="vi">\n<head>\n  <meta charset="utf-8" />\n'
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
            f"  <title>{title}</title>\n  <link rel=\"stylesheet\" href=\"styles.css\" />\n</head>\n<body>\n"
            f'  <main class="shell">\n    <h1>{title}</h1>\n'
            '    <p id="statusTxt">Sẵn sàng hoạt động</p>\n'
            '    <button id="runBtn" type="button" class="btn-primary">Chạy tác vụ</button>\n'
            '  </main>\n  <script src="app.js"></script>\n</body>\n</html>\n'
        )
        files["styles.css"] = (
            ":root { --bg: #f8fafc; --ink: #0f172a; --brand: #2563eb; }\n"
            "body { margin: 0; font-family: system-ui, sans-serif; background: var(--bg); color: var(--ink); }\n"
            ".shell { max-width: 760px; margin: 40px auto; padding: 24px; background: #fff; border: 1px solid #cbd5e1; border-radius: 12px; }\n"
            ".btn-primary { background: var(--brand); color: #fff; border: none; padding: 10px 18px; border-radius: 8px; cursor: pointer; }\n"
            ".btn-primary:focus-visible { outline: 3px solid #93c5fd; outline-offset: 2px; }\n"
        )
        files["app.js"] = (
            "document.getElementById('runBtn').addEventListener('click', () => {\n"
            "  document.getElementById('statusTxt').textContent = 'Đã thực thi thành công';\n"
            "});\n"
        )
        return files

    files = _common_files(title, pkg, "pio test")
    files["platformio.ini"] = "[env:esp32dev]\nplatform = espressif32\nboard = esp32dev\nframework = arduino\nmonitor_speed = 115200\n"
    files["src/main.cpp"] = (
        "#include <Arduino.h>\n\nstatic unsigned long lastTickMs = 0;\n\n"
        "void setup() {\n  Serial.begin(115200);\n}\n\n"
        "void loop() {\n  if (millis() - lastTickMs >= 1000UL) {\n    lastTickMs = millis();\n"
        '    Serial.println("heartbeat");\n  }\n}\n'
    )
    return files


def init_project(template: str, target_dir: str | Path, name: str = "", apply: bool = False) -> dict[str, Any]:
    """Tạo khung dự án mới (mặc định xem trước `apply=False`, không ghi đè tệp đã có)."""
    if template not in TEMPLATES:
        raise ValueError(f"Mẫu không hợp lệ: {template}. Chọn: {', '.join(TEMPLATES)}.")
    target = Path(target_dir).expanduser().resolve()
    reject_symlinks(target)
    title = name.strip() or target.name or template
    pkg = _slug(title)
    planned = _template_files(template, title, pkg)

    conflicts = [rel for rel in planned if (target / rel).exists()]
    if conflicts:
        raise ValueError(f"Thư mục đích đã tồn tại tệp trùng: {', '.join(conflicts[:5])}")
    if apply:
        target.mkdir(parents=True, exist_ok=True)
        for rel, content in planned.items():
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
    return {"ok": True, "mode": "apply" if apply else "dry-run", "template": template, "target": str(target), "files": sorted(planned)}


def main(argv: list[str] | None = None) -> int:
    """Điểm vào dòng lệnh tạo khung dự án chuẩn."""
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", choices=TEMPLATES, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--name", default="")
    parser.add_argument("--apply", action="store_true", help="Ghi thật các tệp khung ra đĩa")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    res = init_project(args.template, args.target, name=args.name, apply=args.apply)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
