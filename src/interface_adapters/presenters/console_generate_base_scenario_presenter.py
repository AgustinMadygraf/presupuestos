"""
Path: src/interface_adapters/presenters/console_generate_base_scenario_presenter.py
"""

from __future__ import annotations

from typing import List

from src.use_cases.generate_base_scenario_result import GenerateBaseScenarioResult


class ConsoleGenerateBaseScenarioPresenter:
    def present(self, result: GenerateBaseScenarioResult) -> List[str]:
        return [
            f"OK: {result.completados_pv} precios extraidos desde {result.pdf_path}",
            (
                "OK: cobertura pv "
                f"{result.pv_coverage:.2%} "
                f"({result.completados_pv}/{result.total_productos_pv}, "
                f"faltantes={result.faltantes_pv})"
            ),
            f"OK: archivo actualizado -> {result.output_path}",
        ]

