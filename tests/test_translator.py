"""Тесты синтаксического разбора, вычисления констант и вывода TOML."""

import tomllib
import unittest

from src.evaluator import SemanticConfigError
from src.parser import ParseConfigError
from src.translator import translate_to_toml


class TranslatorTestCase(unittest.TestCase):
    """Набор тестов для всех конструкций языка варианта 10."""

    def test_numbers_and_strings(self) -> None:
        """Проверяет разбор чисел \\d+\\.\\d* и строк q(...)."""
        source = (
            "pi = 3.14\n"
            "whole = 10.\n"
            "greeting = q(Привет, мир!)\n"
            "escaped = q(Скобка \\) и слэш \\\\)\n"
        )
        toml_out = translate_to_toml(source)
        parsed = tomllib.loads(toml_out)
        self.assertAlmostEqual(parsed["pi"], 3.14)
        self.assertAlmostEqual(parsed["whole"], 10.0)
        self.assertEqual(parsed["greeting"], "Привет, мир!")
        self.assertEqual(parsed["escaped"], "Скобка ) и слэш \\")

    def test_comments_single_and_multiline(self) -> None:
        """Проверяет игнорирование однострочных и многострочных комментариев."""
        source = (
            "{{!--\n"
            "Многострочный комментарий\n"
            "def ignored := 999.0\n"
            "--}}\n"
            "// Однострочный комментарий\n"
            "-- Альтернативный однострочный комментарий\n"
            "threshold = 0.75\n"
        )
        parsed = tomllib.loads(translate_to_toml(source))
        self.assertEqual(parsed, {"threshold": 0.75})

    def test_constants_and_nested_arrays(self) -> None:
        """Проверяет объявление, подстановку констант и вложенные массивы."""
        source = (
            "def base := 1.5\n"
            "def tag := q(node)\n"
            "def pair := [${base}; ${tag};]\n"
            "matrix = [\n"
            "    ${pair};\n"
            "    [2.0; [3.5; ${base}]; q(leaf)];\n"
            "    [];\n"
            "]\n"
        )
        parsed = tomllib.loads(translate_to_toml(source))
        self.assertEqual(
            parsed["matrix"],
            [
                [1.5, "node"],
                [2.0, [3.5, 1.5], "leaf"],
                [],
            ],
        )

    def test_syntax_errors(self) -> None:
        """Проверяет выявление синтаксических ошибок."""
        invalid_cases = [
            "BADNAME = 1.0",
            "value = 42",
            "text = q(unclosed",
            "arr = [1.0, 2.0]",
        ]
        for bad_source in invalid_cases:
            with self.subTest(source=bad_source):
                with self.assertRaises(ParseConfigError):
                    translate_to_toml(bad_source)

    def test_semantic_errors(self) -> None:
        """Проверяет выявление семантических ошибок."""
        with self.assertRaises(SemanticConfigError):
            translate_to_toml("x = ${missing}\n")

        with self.assertRaises(SemanticConfigError):
            translate_to_toml("def a := 1.0\ndef a := 2.0\n")

        with self.assertRaises(SemanticConfigError):
            translate_to_toml("x = 1.0\nx = 2.0\n")


class DomainExamplesTestCase(unittest.TestCase):
    """Тесты примеров конфигураций из разных предметных областей."""

    def test_web_service_example(self) -> None:
        """Проверяет конфигурацию веб-сервиса."""
        with open("examples/web_service.cfg", encoding="utf-8") as handle:
            parsed = tomllib.loads(translate_to_toml(handle.read()))
        self.assertEqual(parsed["service"], "checkout-service")
        self.assertEqual(parsed["connecttimeout"], 2.5)
        self.assertEqual(parsed["retrycount"], 3.0)
        self.assertEqual(len(parsed["endpoints"]), 3)

    def test_robotics_example(self) -> None:
        """Проверяет конфигурацию автономного робота."""
        with open("examples/robotics.cfg", encoding="utf-8") as handle:
            parsed = tomllib.loads(translate_to_toml(handle.read()))
        self.assertEqual(parsed["robotname"], "rover-alpha")
        self.assertEqual(parsed["scanrate"], 40.0)
        self.assertEqual(parsed["speedlimit"], 1.25)
        self.assertEqual(parsed["waypoints"][2], [4.25, 2.0, "goal_zone"])


if __name__ == "__main__":
    unittest.main()