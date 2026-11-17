"""Chỉ chạy sau khi workflow tạo hello.py."""
import importlib.util
from pathlib import Path
import unittest


class HelloTest(unittest.TestCase):
    def test_greeting(self) -> None:
        path = Path(__file__).parent / "generated" / "hello.py"
        self.assertTrue(path.is_file(), "Chưa tạo artifact")
        spec = importlib.util.spec_from_file_location("hello", path)
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(module.greet("Lan"), "Xin chào, Lan")
        self.assertEqual(module.greet(""), "Xin chào, ")


if __name__ == "__main__":
    unittest.main()
