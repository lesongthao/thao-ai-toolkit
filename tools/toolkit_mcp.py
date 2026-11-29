"""MCP Server Stdio siêu nhẹ 2.2.0 thuần Python: giữ gọn đúng 5 công cụ tránh phình schema."""

from __future__ import annotations

import json
import copy
import sqlite3
import sys
from typing import Any

try:
    from .check import run_unified_check
    from .diff_impact import analyze_diff_impact, compact_code_search
    from .init_project import TEMPLATES, init_project
    from .memory_store import VALID_KINDS, format_session_brief, save_handoff, save_memory, search_memories
    from .mcp_validation import invalid_request, rpc_error, validate_arguments
    from .repo_map import build_repo_map, extract_symbol, outline_file, pack_files
    from .workspace_hub import build_workspace_radar
except ImportError:
    from check import run_unified_check
    from diff_impact import analyze_diff_impact, compact_code_search
    from init_project import TEMPLATES, init_project
    from memory_store import VALID_KINDS, format_session_brief, save_handoff, save_memory, search_memories
    from mcp_validation import invalid_request, rpc_error, validate_arguments
    from repo_map import build_repo_map, extract_symbol, outline_file, pack_files
    from workspace_hub import build_workspace_radar

SERVER_INFO = {"name": "toolkit-memory", "version": "2.2.0"}

TOOL_SCHEMAS: tuple[dict[str, Any], ...] = (
    {
        "name": "memory_save",
        "description": "Lưu quyết định lõi (có thể ghim `pinned=true`), lỗi hiểm hoặc bàn giao phiên (`kind='handoff'` tự thay thế bản cũ).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string", "description": "Đường dẫn thư mục dự án."},
                "kind": {"type": "string", "enum": list(VALID_KINDS)},
                "title": {"type": "string", "description": "Tiêu đề ngắn gọn (tùy chọn khi kind='handoff')."},
                "body": {"type": "string", "description": "Nội dung cô đọng, không chứa API key hay mật khẩu."},
                "next_steps": {"type": "string", "description": "Bước kế tiếp rõ ràng (dùng khi kind='handoff')."},
                "tags": {"type": "string", "description": "Từ khóa cách nhau bằng dấu phẩy (tùy chọn)."},
                "pinned": {"type": "boolean", "description": "Đặt true để ghim quy tắc bất biến lên đầu phiên."},
            },
            "required": ["project_dir", "kind", "body"],
        },
    },
    {
        "name": "memory_search",
        "description": "Tra cứu ký ức dự án theo FTS5 BM25 tiếng Việt hoặc lấy tóm tắt phân tầng (`mode='brief'`).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Từ khóa cần tìm; bỏ trống để xem mới nhất."},
                "project_dir": {"type": "string", "description": "Đường dẫn dự án (bỏ trống để tìm mọi dự án)."},
                "mode": {"type": "string", "enum": ["search", "brief"], "description": "Chế độ truy vấn (mặc định search)."},
                "include_archived": {"type": "boolean", "description": "Bao gồm cả các bản handoff/ghi chú cũ đã thay thế."},
                "limit": {"type": "integer", "description": "Số kết quả tối đa (mặc định 8)."},
            },
        },
    },
    {
        "name": "repo_map",
        "description": "Tiết kiệm 75-92% token: map (PageRank), workspace (Radar), outline, symbol, diff (tác động git), search, pack.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace_dir": {"type": "string", "description": "Thư mục gốc dự án hoặc thư mục mẹ đa dự án."},
                "mode": {"type": "string", "enum": ["map", "workspace", "outline", "symbol", "diff", "search", "pack"], "description": "Chế độ chạy (mặc định map)."},
                "focus": {"type": "string", "description": "Từ khóa ưu tiên (mode='map') hoặc chuỗi tìm kiếm (mode='search')."},
                "rel_path": {"type": "string", "description": "Đường dẫn tương đối khi mode='outline' hoặc 'symbol'."},
                "symbol_name": {"type": "string", "description": "Tên class/hàm (mode='symbol') hoặc mốc Git base (mode='diff')."},
                "files": {"type": "array", "items": {"type": "string"}, "description": "Danh sách tệp khi mode='pack'."},
                "max_chars": {"type": "integer", "description": "Giới hạn ký tự trả về (mặc định 12000)."},
            },
            "required": ["workspace_dir"],
        },
    },
    {
        "name": "project_check",
        "description": "Kiểm tra tổng hợp 1 lệnh (chuẩn 400/600 dòng, hàm <=60L, `.gitignore`); bật `changed_only=true` trên kho lớn.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "workspace_dir": {"type": "string", "description": "Thư mục gốc dự án cần kiểm tra."},
                "changed_only": {"type": "boolean", "description": "Chỉ kiểm tra các tệp mới/đang sửa theo Git."},
                "base_ref": {"type": "string", "description": "Mốc Git đối chiếu khi bật changed_only (mặc định HEAD)."},
                "strict": {"type": "boolean", "description": "Nâng toàn bộ cảnh báo thành lỗi chặn."},
            },
            "required": ["workspace_dir"],
        },
    },
    {
        "name": "project_init",
        "description": "Khởi tạo khung dự án chuẩn (python-cli, fastapi-api, web-ui, concierge-demo, esp32-iot); mặc định xem trước apply=false.",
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
)


def tool_definitions() -> list[dict[str, Any]]:
    """Trả danh sách 5 công cụ nội bộ không chồng lấn (chạy cục bộ <30ms)."""
    return copy.deepcopy(list(TOOL_SCHEMAS))


def _handle_memory_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Xử lý hai công cụ `memory_save` và `memory_search`."""
    if name == "memory_save":
        proj = str(args.get("project_dir") or ".")
        kind = str(args.get("kind") or "decision").strip().lower()
        title = str(args.get("title") or "").strip()
        body = str(args.get("body") or "")
        if kind == "handoff" and not title:
            item = save_handoff(proj, summary=body, next_steps=str(args.get("next_steps") or ""))
        else:
            pinned_arg = args.get("pinned")
            item = save_memory(
                project_dir=proj, kind=kind, title=title or "Bàn giao phiên hiện hành",
                body=body, tags=str(args.get("tags") or ""),
                pinned=bool(pinned_arg) if isinstance(pinned_arg, bool) else None,
            )
        return {"ok": True, "item": item}

    proj_raw = str(args.get("project_dir") or "").strip()
    if str(args.get("mode") or "search") == "brief":
        return {"ok": True, "brief": format_session_brief(proj_raw or ".")}
    items = search_memories(
        query=str(args.get("query") or ""), project_dir=proj_raw or None,
        limit=int(args.get("limit") or 8), include_archived=bool(args.get("include_archived", False)),
    )
    return {"ok": True, "count": len(items), "items": items}


def dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Định tuyến lời gọi công cụ MCP tới đúng hàm nghiệp vụ trong `tools/`."""
    validate_arguments(name, args, TOOL_SCHEMAS)
    if name in {"memory_save", "memory_search"}:
        return _handle_memory_call(name, args)
    if name == "repo_map":
        ws, mode, max_chars = str(args.get("workspace_dir") or "."), str(args.get("mode") or "map"), int(args.get("max_chars") or 12000)
        if mode == "workspace":
            return build_workspace_radar(ws)
        if mode == "outline":
            return outline_file(ws, str(args.get("rel_path") or ""))
        if mode == "symbol":
            return extract_symbol(ws, str(args.get("rel_path") or ""), str(args.get("symbol_name") or ""))
        if mode == "diff":
            return analyze_diff_impact(ws, base_ref=str(args.get("symbol_name") or "HEAD"), max_chars=max_chars)
        if mode == "search":
            return compact_code_search(ws, query=str(args.get("focus") or ""))
        if mode == "pack":
            raw_files = args.get("files") if isinstance(args.get("files"), list) else []
            return pack_files(ws, [str(x) for x in raw_files], max_chars=max_chars)
        return build_repo_map(ws, focus=str(args.get("focus") or ""), max_chars=max_chars)
    if name == "project_check":
        return run_unified_check(
            str(args.get("workspace_dir") or "."), strict=bool(args.get("strict", False)),
            changed_only=bool(args.get("changed_only", False)), base_ref=str(args.get("base_ref") or "HEAD"),
        )
    if name == "project_init":
        return init_project(
            template=str(args.get("template") or "python-cli"), target_dir=str(args.get("target_dir") or ""),
            name=str(args.get("name") or ""), apply=bool(args.get("apply", False)),
        )
    raise ValueError(f"Công cụ không tồn tại: {name}")


def handle_rpc(request: Any) -> dict[str, Any] | None:
    """Xử lý một yêu cầu JSON-RPC 2.0 chuẩn MCP Stdio."""
    if invalid_request(request):
        return rpc_error(None, -32600, "Yêu cầu JSON-RPC không hợp lệ.")
    method, req_id = request.get("method"), request.get("id")
    if method == "notifications/initialized" or req_id is None:
        return None
    params = request.get("params", {})
    if not isinstance(params, dict):
        return rpc_error(req_id, -32602, "params phải là object JSON.")
    if method == "initialize":
        proto = str(params.get("protocolVersion") or "2024-11-05")
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": proto, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tool_definitions()}}
    if method == "tools/call":
        try:
            payload = dispatch_tool(str(params.get("name") or ""), params.get("arguments", {}))
        except (OSError, ValueError, TypeError, SyntaxError, sqlite3.Error) as exc:
            payload = {"ok": False, "error": exc.msg if isinstance(exc, SyntaxError) else str(exc)}
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}], "isError": not bool(payload.get("ok", False))}}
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
        resp = handle_rpc(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
