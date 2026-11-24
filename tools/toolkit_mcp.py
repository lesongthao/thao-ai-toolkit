"""MCP Server Stdio siêu nhẹ thuần Python cho Memory SQLite FTS5, AST Repo-Map, Check và Scaffold."""

from __future__ import annotations

import json
import sqlite3
import sys
from typing import Any

try:
    from .check import run_unified_check
    from .init_project import TEMPLATES, init_project
    from .memory_store import VALID_KINDS, save_memory, search_memories
    from .repo_map import build_repo_map, extract_symbol, pack_files
except ImportError:
    from check import run_unified_check
    from init_project import TEMPLATES, init_project
    from memory_store import VALID_KINDS, save_memory, search_memories
    from repo_map import build_repo_map, extract_symbol, pack_files

SERVER_INFO = {"name": "toolkit-memory", "version": "1.0.0"}


def tool_definitions() -> list[dict[str, Any]]:
    """Khai báo 5 công cụ nội bộ chạy tức thì (<20ms, không gọi LLM ngoài)."""
    return [
        {
            "name": "memory_save",
            "description": "Lưu quyết định kiến trúc, nguyên nhân lỗi hiểm hoặc quy ước dự án vào SQLite FTS5 để nhớ xuyên phiên.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "project_dir": {"type": "string", "description": "Đường dẫn tuyệt đối thư mục dự án."},
                    "kind": {"type": "string", "enum": list(VALID_KINDS)},
                    "title": {"type": "string", "description": "Tiêu đề ngắn gọn (cùng kind+title sẽ tự cập nhật)."},
                    "body": {"type": "string", "description": "Nội dung cô đọng, không chứa API key hay mật khẩu."},
                    "tags": {"type": "string", "description": "Từ khóa cách nhau bằng dấu phẩy (tùy chọn)."},
                },
                "required": ["project_dir", "kind", "title", "body"],
            },
        },
        {
            "name": "memory_search",
            "description": "Tìm ký ức dự án theo từ khóa (hỗ trợ tiếng Việt không dấu) hoặc lấy các mục mới nhất.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Từ khóa cần tìm; bỏ trống để xem mới nhất."},
                    "project_dir": {"type": "string", "description": "Đường dẫn dự án (bỏ trống để tìm mọi dự án)."},
                    "limit": {"type": "integer", "description": "Số kết quả tối đa (mặc định 8)."},
                },
            },
        },
        {
            "name": "repo_map",
            "description": "Tiết kiệm 70-90% token đọc mã: mode='map' (khung AST class/hàm), 'symbol' (đọc 1 hàm), hoặc 'pack' (gom tệp chọn lọc).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "workspace_dir": {"type": "string", "description": "Thư mục gốc dự án."},
                    "mode": {"type": "string", "enum": ["map", "symbol", "pack"], "description": "Chế độ chạy (mặc định map)."},
                    "focus": {"type": "string", "description": "Từ khóa ưu tiên tệp liên quan khi mode='map'."},
                    "rel_path": {"type": "string", "description": "Đường dẫn tương đối khi mode='symbol'."},
                    "symbol_name": {"type": "string", "description": "Tên class/hàm (hoặc Class.method) khi mode='symbol'."},
                    "files": {"type": "array", "items": {"type": "string"}, "description": "Danh sách tệp khi mode='pack'."},
                    "max_chars": {"type": "integer", "description": "Giới hạn ký tự trả về (mặc định 12000)."},
                },
                "required": ["workspace_dir"],
            },
        },
        {
            "name": "project_check",
            "description": "Chạy kiểm tra tổng hợp 1 lệnh: dòng code (300/500), Type Hints, bí mật .env, UI Slop, Markdown/Mermaid và Game 3D.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "workspace_dir": {"type": "string", "description": "Thư mục gốc dự án cần kiểm tra."},
                    "strict": {"type": "boolean", "description": "Nâng toàn bộ cảnh báo thành lỗi chặn."},
                },
                "required": ["workspace_dir"],
            },
        },
        {
            "name": "project_init",
            "description": "Khởi tạo khung dự án chuẩn (python-cli, fastapi-api, web-ui, esp32-iot); mặc định xem trước apply=false.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "template": {"type": "string", "enum": list(TEMPLATES)},
                    "target_dir": {"type": "string", "description": "Thư mục đích tạo dự án."},
                    "name": {"type": "string", "description": "Tên dự án (tùy chọn)."},
                    "apply": {"type": "boolean", "description": "Đặt true để ghi tệp thật xuống đĩa."},
                },
                "required": ["template", "target_dir"],
            },
        },
    ]


def dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Định tuyến lời gọi công cụ MCP tới đúng hàm nghiệp vụ trong `tools/`."""
    if name == "memory_save":
        item = save_memory(
            project_dir=str(args.get("project_dir") or "."),
            kind=str(args.get("kind") or "decision"),
            title=str(args.get("title") or ""),
            body=str(args.get("body") or ""),
            tags=str(args.get("tags") or ""),
        )
        return {"ok": True, "item": item}
    if name == "memory_search":
        items = search_memories(
            query=str(args.get("query") or ""),
            project_dir=str(args.get("project_dir") or "") or None,
            limit=int(args.get("limit") or 8),
        )
        return {"ok": True, "count": len(items), "items": items}
    if name == "repo_map":
        ws = str(args.get("workspace_dir") or ".")
        mode = str(args.get("mode") or "map")
        max_chars = int(args.get("max_chars") or 12000)
        if mode == "symbol":
            return extract_symbol(ws, str(args.get("rel_path") or ""), str(args.get("symbol_name") or ""))
        if mode == "pack":
            raw_files = args.get("files") if isinstance(args.get("files"), list) else []
            return pack_files(ws, [str(x) for x in raw_files], max_chars=max_chars)
        return build_repo_map(ws, focus=str(args.get("focus") or ""), max_chars=max_chars)
    if name == "project_check":
        return run_unified_check(str(args.get("workspace_dir") or "."), strict=bool(args.get("strict", False)))
    if name == "project_init":
        return init_project(
            template=str(args.get("template") or "python-cli"),
            target_dir=str(args.get("target_dir") or ""),
            name=str(args.get("name") or ""),
            apply=bool(args.get("apply", False)),
        )
    raise ValueError(f"Công cụ không tồn tại: {name}")


def handle_rpc(request: dict[str, Any]) -> dict[str, Any] | None:
    """Xử lý một yêu cầu JSON-RPC 2.0 chuẩn MCP Stdio."""
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") if isinstance(request.get("params"), dict) else {}
    if method == "notifications/initialized" or req_id is None:
        return None
    if method == "initialize":
        proto = str(params.get("protocolVersion") or "2024-11-05")
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": proto, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tool_definitions()}}
    if method == "tools/call":
        name = str(params.get("name") or "")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        try:
            payload = dispatch_tool(name, args)
        except (OSError, ValueError, TypeError, sqlite3.Error, FileNotFoundError) as exc:
            payload = {"ok": False, "error": str(exc)}
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}], "isError": not bool(payload.get("ok", False))},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Phương thức không hỗ trợ: {method}"}}


def main() -> int:
    """Vòng lặp đọc JSON-RPC trên stdin và xuất phản hồi JSON-RPC ra stdout."""
    for stream, fn in ((sys.stdin, "reconfigure"), (sys.stdout, "reconfigure")):
        if hasattr(stream, fn):
            getattr(stream, fn)(encoding="utf-8", errors="replace")
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError as exc:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}) + "\n")
            sys.stdout.flush()
            continue
        if isinstance(req, dict):
            resp = handle_rpc(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
