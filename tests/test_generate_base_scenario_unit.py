from __future__ import annotations

import unittest
from pathlib import Path

from src.entities.producto_pv import ProductoPV
from src.use_cases.generate_base_scenario import (
    compute_pv_coverage,
    generate_base_scenario,
    merge_pv,
    normalize_codigo,
    normalize_color,
    normalize_tipo_bolsa,
)


class GenerateBaseScenarioUnitTest(unittest.TestCase):
    def test_normalize_codigo_keeps_last_digits_and_zero_pads(self) -> None:
        self.assertEqual("001234", normalize_codigo("12-34"))
        self.assertEqual("000007", normalize_codigo(7))
        self.assertEqual("ABC", normalize_codigo("ABC"))

    def test_normalize_color_maps_blanCa_to_blanco(self) -> None:
        self.assertEqual("BLANCO", normalize_color("blanca"))
        self.assertEqual("NEGRO", normalize_color("  negro  "))

    def test_normalize_tipo_bolsa_variants(self) -> None:
        self.assertEqual("CON_MANIJA", normalize_tipo_bolsa("conmanija"))
        self.assertEqual("CON_MANIJA", normalize_tipo_bolsa("con-maniJa"))
        self.assertEqual("SIN_MANIJA", normalize_tipo_bolsa("sinmanija"))
        self.assertEqual("SIN_MANIJA", normalize_tipo_bolsa("sin-maniJa"))
        self.assertEqual("ESPECIAL", normalize_tipo_bolsa("especial"))

    def test_merge_pv_uses_normalized_matching_keys(self) -> None:
        base_items = [
            ProductoPV("001234", "BLANCO", "CON_MANIJA", None),
            ProductoPV("000999", "MARRON", "SIN_MANIJA", None),
        ]
        extracted_items = [ProductoPV.from_raw({"codigo": "12-34", "color": "blanca", "tipo_bolsa": "conmanija", "pv": 1500.0})]

        merged = merge_pv(base_items, extracted_items)

        self.assertEqual(1500.0, merged[0].pv)
        self.assertIsNone(merged[1].pv)

    def test_compute_pv_coverage(self) -> None:
        self.assertEqual(0.0, compute_pv_coverage([]))

        items = [
            ProductoPV("000001", "BLANCO", "CON_MANIJA", 100.0),
            ProductoPV("000002", "BLANCO", "CON_MANIJA", None),
            ProductoPV("000003", "BLANCO", "CON_MANIJA", 200.0),
            ProductoPV("000004", "BLANCO", "CON_MANIJA", None),
        ]
        self.assertEqual(0.5, compute_pv_coverage(items))

    def test_producto_pv_from_raw_normalizes_and_to_raw_roundtrip(self) -> None:
        productos = [ProductoPV.from_raw({"codigo": "1-2-3", "color": "blanca", "tipo_bolsa": "sin manija", "pv": 10.0})]
        self.assertEqual(
            {"codigo": "000123", "color": "BLANCO", "tipo_bolsa": "SIN_MANIJA", "pv": 10.0},
            productos[0].to_raw(),
        )

    def test_producto_pv_rejects_invalid_codigo(self) -> None:
        with self.assertRaisesRegex(ValueError, "codigo invalido"):
            ProductoPV("12A", "BLANCO", "CON_MANIJA", 10.0)

    def test_producto_pv_rejects_invalid_color(self) -> None:
        with self.assertRaisesRegex(ValueError, "color invalido"):
            ProductoPV("000123", "NEGRO", "CON_MANIJA", 10.0)

    def test_producto_pv_rejects_invalid_tipo_bolsa(self) -> None:
        with self.assertRaisesRegex(ValueError, "tipo_bolsa invalido"):
            ProductoPV("000123", "BLANCO", "ESPECIAL", 10.0)

    def test_producto_pv_rejects_negative_pv(self) -> None:
        with self.assertRaisesRegex(ValueError, "pv invalido"):
            ProductoPV("000123", "BLANCO", "CON_MANIJA", -1.0)

    def test_producto_pv_from_raw_rejects_missing_required_field(self) -> None:
        with self.assertRaisesRegex(ValueError, "falta campo requerido: tipo_bolsa"):
            ProductoPV.from_raw({"codigo": "000123", "color": "blanco", "pv": 1.0})

    def test_use_case_wraps_domain_validation_error_as_business_error(self) -> None:
        class _Extractor:
            def extract_pv_entries(self, pdf_path: Path) -> list[ProductoPV]:
                return [ProductoPV("000123", "BLANCO", "CON_MANIJA", 100.0)]

        class _Repo:
            def load_payload(self, output_path: Path) -> object:
                raise ValueError("productos_pv[0] invalido: color invalido 'NEGRO'")

            def save_payload(self, output_path: Path, payload: object) -> None:
                raise AssertionError("no deberia guardar al fallar validacion")

        with self.assertRaisesRegex(RuntimeError, "Datos invalidos detectados en productos_pv"):
            generate_base_scenario(
                pdf_path=Path(__file__),
                output_path=Path("dummy.json"),
                extractor=_Extractor(),
                repository=_Repo(),
            )


if __name__ == "__main__":
    unittest.main()
