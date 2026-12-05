"""Тесты интерфейса командной строки."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.cli import main


class CliTestCase(unittest.TestCase):
    """Проверяет работу CLI при чтении файла и выводе в stdout."""

    def test_cli_outputs_toml_to_stdout(self) -> None:
        """Проверяет успешную трансляцию файла в стандартный вывод."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            cfg_path = Path(tmp_dir) / "app.cfg"
            cfg_path.write_text(
                "def port := 8080.0\nlistenport = ${port}\n",
                encoding="utf-8",
            )
            out_buf = io.StringIO()
            with redirect_stdout(out_buf):
                code = main(["-i", str(cfg_path)])
            self.assertEqual(code, 0)
            self.assertIn("listenport = 8080.0", out_buf.getvalue())

    def test_cli_missing_file_returns_error(self) -> None:
        """Проверяет возврат кода ошибки при отсутствии файла."""
        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            code = main(["-i", "/tmp/nonexistent_cfg_12345.cfg"])
        self.assertEqual(code, 1)
        self.assertIn("Ошибка ввода-вывода", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()