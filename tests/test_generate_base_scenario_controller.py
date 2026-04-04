"""
Path: tests/test_generate_base_scenario_controller.py
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.controllers.generate_base_scenario_controller import run_generate_base_scenario
from src.entities.producto_pv import ProductoPV
from src.infrastructure.json.scenario_json_repository import JsonScenarioRepository
from src.use_cases.generate_base_scenario_result import GenerateBaseScenarioResult
from src.use_cases.ports import GenerateBaseScenarioPresenterPort


class _StubExtractor:
    def __init__(self, items: list[ProductoPV]) -> None:
        self._items = items

    def extract_pv_entries(self, pdf_path: Path) -> list[ProductoPV]:
        return self._items


class _SpyPresenter(GenerateBaseScenarioPresenterPort):
    def __init__(self) -> None:
        self.received_result: GenerateBaseScenarioResult | None = None

    def present(self, result: GenerateBaseScenarioResult) -> list[str]:
        self.received_result = result
        return [f"lines:{result.completados_pv}"]


class GenerateBaseScenarioControllerTest(unittest.TestCase):
    def test_controller_orchestrates_use_case_and_presenter(self) -> None:
        repo = JsonScenarioRepository()
        presenter = _SpyPresenter()

        initial_payload = {
            "metadata": {"version": 1, "descripcion": "test"},
            "moneda": "ARS",
            "costo_fijo": {"monto": None, "periodo": None},
            "productos_mix": [],
            "productos_pv": [ProductoPV("000123", "BLANCO", "CON_MANIJA", None)],
            "productos_cv": [],
        }
        extracted = [ProductoPV("000123", "BLANCO", "CON_MANIJA", 100.0)]

        with tempfile.TemporaryDirectory() as tmp_dir:
            pdf_path = Path(__file__)
            output_path = Path(tmp_dir) / "escenario.json"
            repo.save_payload(output_path, initial_payload)

            lines = run_generate_base_scenario(
                pdf_path=pdf_path,
                output_path=output_path,
                extractor=_StubExtractor(extracted),
                repository=repo,
                presenter=presenter,
            )

        self.assertEqual(["lines:1"], lines)
        self.assertIsNotNone(presenter.received_result)
        assert presenter.received_result is not None
        self.assertEqual(1, presenter.received_result.total_productos_pv)
        self.assertEqual(1, presenter.received_result.completados_pv)
        self.assertEqual(0, presenter.received_result.faltantes_pv)


if __name__ == "__main__":
    unittest.main()

