"""
Path: src/use_cases/generate_base_scenario.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List
from src.entities.producto_pv import ProductoPV
from src.use_cases.generate_base_scenario_result import GenerateBaseScenarioResult
from src.use_cases.ports import PriceExtractorPort, ScenarioRepositoryPort

MIN_PV_COVERAGE = 0.90


def normalize_codigo(value: object) -> str:
    return ProductoPV.normalize_codigo(value)


def normalize_color(value: object) -> str:
    return ProductoPV.normalize_color(value)


def normalize_tipo_bolsa(value: object) -> str:
    return ProductoPV.normalize_tipo_bolsa(value)


def merge_pv(
    base_items: Iterable[ProductoPV],
    extracted_items: Iterable[ProductoPV],
) -> List[ProductoPV]:
    extracted_map = {item.key(): item.pv for item in extracted_items}
    merged: List[ProductoPV] = []
    for item in base_items:
        merged.append(
            ProductoPV(
                codigo=item.codigo,
                color=item.color,
                tipo_bolsa=item.tipo_bolsa,
                pv=extracted_map.get(item.key()),
            )
        )
    return merged


def compute_pv_coverage(productos_pv: Iterable[ProductoPV]) -> float:
    items = list(productos_pv)
    if not items:
        return 0.0
    filled = sum(1 for item in items if item.pv is not None)
    return filled / len(items)


def generate_base_scenario(
    pdf_path: Path,
    output_path: Path,
    extractor: PriceExtractorPort,
    repository: ScenarioRepositoryPort,
) -> GenerateBaseScenarioResult:
    if not pdf_path.exists():
        raise FileNotFoundError(f"No existe el PDF: {pdf_path}")

    try:
        extracted_pv = extractor.extract_pv_entries(pdf_path)
        payload = repository.load_payload(output_path)
    except ValueError as exc:
        raise RuntimeError(f"Datos invalidos detectados en productos_pv: {exc}") from exc

    if not extracted_pv:
        raise RuntimeError("No se extrajeron filas de precios del PDF.")

    if len(payload["productos_pv"]) == 0:
        raise RuntimeError("Plantilla invalida: productos_pv esta vacio.")

    merged_productos_pv = merge_pv(payload["productos_pv"], extracted_pv)
    pv_coverage = compute_pv_coverage(merged_productos_pv)
    total_productos_pv = len(merged_productos_pv)
    completados_pv = sum(1 for item in merged_productos_pv if item.pv is not None)
    faltantes_pv = total_productos_pv - completados_pv

    if pv_coverage < MIN_PV_COVERAGE:
        raise RuntimeError(
            f"Cobertura pv insuficiente: {pv_coverage:.2%} < {MIN_PV_COVERAGE:.0%} "
            f"(faltantes: {faltantes_pv}/{total_productos_pv})."
        )
    payload["productos_pv"] = merged_productos_pv
    repository.save_payload(output_path, payload)
    return GenerateBaseScenarioResult(
        pdf_path=pdf_path,
        output_path=output_path,
        total_productos_pv=total_productos_pv,
        completados_pv=completados_pv,
        faltantes_pv=faltantes_pv,
        pv_coverage=pv_coverage,
    )
