"""Module ví dụ tạo lời chào theo nhiệm vụ EXAMPLE-WORKFLOW."""


def greet(name: str) -> str:
    """Tạo chuỗi lời chào theo định dạng 'Xin chào, {name}'.

    Args:
        name: Tên người hoặc chuỗi cần chào.

    Returns:
        Chuỗi lời chào hoàn chỉnh.
    """
    return "Xin chào, " + name
