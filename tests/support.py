"""Tiện ích test Windows: môi trường cục bộ, kho Git tạm và tiến trình UTF-8."""

from __future__ import annotations

import contextlib
import os
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@contextlib.contextmanager
def temporary_environment(**changes: str) -> Iterator[None]:
    """Chỉ phục hồi khóa bị đổi; tránh clear toàn bộ environ làm mất giá trị rỗng Windows."""
    previous = {key: os.environ.get(key) for key in changes}
    os.environ.update(changes)
    try:
        yield
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class IsolatedToolkitTest(unittest.TestCase):
    """Cô lập tệp, bộ nhớ và cấu hình Git trong từng trường hợp kiểm thử."""

    def setUp(self) -> None:
        """Tạo dự án có Unicode và khoảng trắng để kiểm chứng đường dẫn Windows."""
        temporary = tempfile.TemporaryDirectory(prefix="toolkit-windows-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "dự án mẫu"
        self.root.mkdir()
        self.db_path = self.base / "home # dữ liệu" / "memory.db"
        self.enterContext(temporary_environment(
            THAO_TOOLKIT_HOME=str(self.db_path.parent), GIT_CONFIG_COUNT="0",
            GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
        ))

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Chạy Git trong kho thử nghiệm và giữ stderr để chẩn đoán lỗi thực tế."""
        proc = subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                              text=True, encoding="utf-8", timeout=15, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc

    def init_git(self, commit: bool = False) -> None:
        """Khởi tạo kho Git thật hoàn toàn trong thư mục tạm."""
        self.git("init", "-b", "test-main")
        self.git("config", "user.name", "Toolkit Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "core.autocrlf", "false")
        if commit:
            self.git("add", ".")
            self.git("-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "fixture")

    def cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        """Gọi CLI từ thư mục khác bằng UTF-8, không phụ thuộc thư mục hiện tại."""
        return subprocess.run([sys.executable, "-X", "utf8", "-B", str(ROOT / "tools/tk.py"), *args],
                              cwd=self.base, capture_output=True, text=True, encoding="utf-8", timeout=20)
