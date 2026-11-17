"""Kiểm công cụ có sẵn bằng --version; không đăng nhập hay gọi mạng."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from .common import configure_output
    from .cli_defaults import antigravity_fallback, load_defaults, resolve_argv
except ImportError:
    from common import configure_output
    from cli_defaults import antigravity_fallback, load_defaults, resolve_argv


def locate(*names: str) -> str | None:
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    return None


def version(name: str, path: str | None) -> dict:
    if not path:
        return {"tool": name, "found": False}
    try:
        command = resolve_argv([path, "--version"])
        result = subprocess.run(command, capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=15,
                                stdin=subprocess.DEVNULL, check=False)
        lines = (result.stdout or result.stderr).strip().splitlines()
        output = lines[0][:300] if lines else "(không có phiên bản trả về)"
        return {"tool": name, "found": True, "path": path,
                "exit_code": result.returncode, "version": output}
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return {"tool": name, "found": True, "path": path,
                "error": type(exc).__name__}


def doctor() -> dict:
    agy = locate("agy.exe", "agy")
    if not agy:
        fallback = antigravity_fallback()
        if fallback is not None:
            agy = str(fallback)
    paths = {
        "python": sys.executable,
        "git": locate("git.exe", "git"),
        "node": locate("node.exe", "node"),
        "codex": locate("codex.cmd", "codex.exe", "codex"),
        "agy": agy,
    }
    results = [version(name, path) for name, path in paths.items()]
    return {"ok": all(item.get("exit_code") == 0 for item in results), "tools": results,
            "agent_defaults": load_defaults(),
            "scope": "Chỉ tìm executable và gọi --version; chưa kiểm đăng nhập, "
                     "hạn mức, quyền sandbox hoặc chất lượng phản hồi agent."}


def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = doctor()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for item in result["tools"]:
            status = item.get("version", item.get("error", "Chưa tìm thấy"))
            print(f"{item['tool']}: {status}")
        print(result["scope"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
