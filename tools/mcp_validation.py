"""Kiểm tra kiểu JSON-RPC và đối số MCP mà không thêm thư viện JSON Schema."""

from __future__ import annotations

from typing import Any


def rpc_error(request_id: str | int | None, code: int, message: str) -> dict[str, Any]:
    """Tạo phản hồi lỗi JSON-RPC có cấu trúc cố định."""
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def invalid_request(request: Any) -> bool:
    """Nhận diện phong bì RPC sai mà không truy cập thuộc tính trên kiểu bất thường."""
    if not isinstance(request, dict):
        return True
    req_id = request.get("id")
    return (
        request.get("jsonrpc") != "2.0"
        or not isinstance(request.get("method"), str)
        or (req_id is not None and type(req_id) not in (str, int))
    )


def validate_arguments(name: str, args: Any, schemas: tuple[dict[str, Any], ...]) -> None:
    """Áp dụng kiểu và enum đã công bố, ngăn chuỗi 'false' biến thành thao tác ghi."""
    definition = next((s for s in schemas if s["name"] == name), None)
    if definition is None:
        raise ValueError(f"Công cụ không tồn tại: {name}")
    if not isinstance(args, dict):
        raise ValueError("arguments phải là object JSON.")
    schema = definition["inputSchema"]
    for key in schema.get("required", []):
        if key not in args:
            raise ValueError(f"Thiếu tham số bắt buộc: {key}")
    types = {"string": str, "boolean": bool, "integer": int, "array": list}
    for key, spec in schema["properties"].items():
        if key not in args:
            continue
        value = args[key]
        if type(value) is not types[spec["type"]]:
            raise ValueError(f"Sai kiểu tham số {key}: cần {spec['type']}.")
        if "enum" in spec and value not in spec["enum"]:
            raise ValueError(f"Giá trị tham số {key} không hợp lệ.")
        if spec["type"] == "array" and not all(isinstance(item, str) for item in value):
            raise ValueError(f"{key} chỉ nhận danh sách chuỗi.")
