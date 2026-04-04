"""
Path: tests/test_console_generate_base_scenario_presenter.py
"""

from __future__ import annotations

import unittest
from pathlib import Path

from src.interface_adapters.presenters.console_generate_base_scenario_presenter import (
    ConsoleGenerateBaseScenarioPresenter,
)
from src.use_cases.generate_base_scenario_result import GenerateBaseScenarioResult


class ConsoleGenerateBaseScenarioPresenterTest(unittest.TestCase):
    def test_present_formats_expected_lines(self) -> None:
        presenter = ConsoleGenerateBaseScenarioPresenter()
        result = GenerateBaseScenarioResult(
            pdf_path=Path("data/precios.pdf"),
            output_path=Path("data/escenario_base.json"),
            total_productos_pv=40,
            completados_pv=36,
            faltantes_pv=4,
            pv_coverage=0.9,
        )

        lines = presenter.present(result)

        self.assertEqual(3, len(lines))
        self.assertIn("36 precios extraidos", lines[0])
        self.assertIn("90.00%", lines[1])
        self.assertIn("(36/40, faltantes=4)", lines[1])
        self.assertIn("archivo actualizado", lines[2])


if __name__ == "__main__":
    unittest.main()

