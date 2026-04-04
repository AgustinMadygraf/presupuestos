"""
Path: src/use_cases/generate_base_scenario.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from src.use_cases.ports import PriceExtractorPort, ScenarioRepositoryPort

MIN_PV_COVERAGE = 0.90


def normalize_codigo(value: object) -> str:
    digits = "".join(ch for ch in str(value).strip() if ch.isdigit())
    if not digits:
        return str(value).strip()
    return digits.zfill(6)


def normalize_color(value: object) -> str:
    token = str(value).strip().upper()
    if token == "BLANCA":
        return "BLANCO"
    return token


def normalize_tipo_bolsa(value: object) -> str:
    token = str(value).strip().upper().replace(" ", "_")
    if token in {"CONMANIJA", "CON-MANIJA"}:
        return "CON_MANIJA"
    if token in {"SINMANIJA", "SIN-MANIJA"}:
        return "SIN_MANIJA"
    return token


def key_of(item: Dict[str, object]) -> Tuple[str, str, str]:
    return (
        normalize_codigo(item["codigo"]),
        normalize_color(item["color"]),
        normalize_tipo_bolsa(item["tipo_bolsa"]),
    )


def merge_pv(
    base_items: Iterable[Dict[str, object]],
    extracted_items: Iterable[Dict[str, object]],
) -> List[Dict[str, object]]:
    extracted_map = {key_of(item): item["pv"] for item in extracted_items}
    merged: List[Dict[str, object]] = []
    for item in base_items:
        current = dict(item)
        key = key_of(current)
        current["pv"] = extracted_map.get(key, None)
        merged.append(current)
    return merged


def compute_pv_coverage(productos_pv: Iterable[Dict[str, object]]) -> float:
    items = list(productos_pv)
    if not items:
        return 0.0
    filled = sum(1 for item in items if item.get("pv") is not None)
    return filled / len(items)


def execute(
    pdf_path: Path,
    output_path: Path,
    extractor: PriceExtractorPort,
    repository: ScenarioRepositoryPort,
) -> Dict[str, object]:
    if not pdf_path.exists():
        raise FileNotFoundError(f"No existe el PDF: {pdf_path}")

    extracted_pv = extractor.extract_pv_entries(pdf_path)
    if not extracted_pv:
        raise RuntimeError("No se extrajeron filas de precios del PDF.")

    payload = repository.load_payload(output_path)
    if "productos_pv" not in payload or not isinstance(payload["productos_pv"], list):
        raise RuntimeError("Plantilla invalida: falta lista productos_pv.")
    if len(payload["productos_pv"]) == 0:
        raise RuntimeError("Plantilla invalida: productos_pv esta vacio.")

    payload["productos_pv"] = merge_pv(payload["productos_pv"], extracted_pv)
    pv_coverage = compute_pv_coverage(payload.get("productos_pv", []))
    if pv_coverage < MIN_PV_COVERAGE:
        null_count = sum(1 for item in payload["productos_pv"] if item.get("pv") is None)
        raise RuntimeError(
            f"Cobertura pv insuficiente: {pv_coverage:.2%} < {MIN_PV_COVERAGE:.0%} "
            f"(faltantes: {null_count}/{len(payload['productos_pv'])})."
        )
    repository.save_payload(output_path, payload)
    return payload
