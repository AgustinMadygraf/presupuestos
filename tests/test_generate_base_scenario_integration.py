"""
Path: tests/test_generate_base_scenario_integration.py
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.entities.producto_pv import ProductoPV
from src.infrastructure.json.scenario_json_repository import JsonScenarioRepository
from src.infrastructure.pdfplumper.price_list_extractor import PdfPlumberPriceExtractor
from src.use_cases.generate_base_scenario import generate_base_scenario

REPO_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = REPO_ROOT / "data" / "ABRIL 2026 MADYPACK.pdf"

EXPECTED_MISSING_KEYS = {
    ("120826", "BLANCO", "CON_MANIJA"),
    ("120826", "BLANCO", "SIN_MANIJA"),
    ("221020", "MARRON", "CON_MANIJA"),
    ("221020", "MARRON", "SIN_MANIJA"),
}


def key_of(item: ProductoPV) -> tuple[str, str, str]:
    return (item.codigo, item.color, item.tipo_bolsa)


class GenerateBaseScenarioIntegrationTest(unittest.TestCase):
    def test_execute_preserves_expected_missing_pv_as_null(self) -> None:
        extractor = PdfPlumberPriceExtractor()
        repo = JsonScenarioRepository()
        extracted = extractor.extract_pv_entries(PDF_PATH)
        extracted_map = {key_of(item): item.pv for item in extracted}

        initial_productos_pv = []
        for key, _pv in extracted_map.items():
            initial_productos_pv.append(
                ProductoPV(codigo=key[0], color=key[1], tipo_bolsa=key[2], pv=None)
            )
        for codigo, color, tipo in EXPECTED_MISSING_KEYS:
            initial_productos_pv.append(
                ProductoPV(codigo=codigo, color=color, tipo_bolsa=tipo, pv=None)
            )

        initial_payload = {
            "metadata": {"version": None, "descripcion": None},
            "moneda": None,
            "costo_fijo": {"monto": None, "periodo": None},
            "productos_mix": [],
            "productos_pv": initial_productos_pv,
            "productos_cv": [],
        }

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "escenario_base.json"
            repo.save_payload(output_path, initial_payload)
            result = generate_base_scenario(
                PDF_PATH, output_path, extractor=extractor, repository=repo
            )
            payload = repo.load_payload(output_path)

        productos_pv = payload["productos_pv"]
        null_keys = {key_of(item) for item in productos_pv if item.pv is None}
        self.assertEqual(EXPECTED_MISSING_KEYS, null_keys)
        self.assertEqual(len(productos_pv), result.total_productos_pv)
        self.assertEqual(len(EXPECTED_MISSING_KEYS), result.faltantes_pv)

    def test_extractor_expected_row_count(self) -> None:
        extractor = PdfPlumberPriceExtractor()
        extracted = extractor.extract_pv_entries(PDF_PATH)
        keys = [key_of(item) for item in extracted]
        self.assertEqual(38, len(extracted))
        self.assertEqual(len(keys), len(set(keys)))


if __name__ == "__main__":
    unittest.main()
