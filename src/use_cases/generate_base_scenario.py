"""
Path: src/use_cases/generate_base_scenario.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Tuple

from src.use_cases.ports import PriceExtractorPort, ScenarioRepositoryPort


def key_of(item: Dict[str, object]) -> Tuple[str, str, str]:
    return (
        str(item["codigo"]),
        str(item["color"]),
        str(item["tipo_bolsa"]),
    )


def merge_pv(
    base_items: Iterable[Dict[str, object]],
    extracted_items: Iterable[Dict[str, object]],
) -> List[Dict[str, object]]:
    extracted_map = {key_of(item): item["pv"] for item in extracted_items}
    merged: List[Dict[str, object]] = []
    seen = set()

    for item in base_items:
        current = dict(item)
        key = key_of(current)
        if key in extracted_map:
            current["pv"] = extracted_map[key]
        merged.append(current)
        seen.add(key)

    for item in extracted_items:
        key = key_of(item)
        if key in seen:
            continue
        merged.append(dict(item))
        seen.add(key)

    merged.sort(key=lambda x: (str(x["codigo"]), str(x["color"]), str(x["tipo_bolsa"])))
    return merged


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
    payload.setdefault("metadata", {})
    payload["metadata"]["version"] = 1
    payload["metadata"]["descripcion"] = "Extraido de ABRIL 2026 MADYPACK.pdf"
    payload["moneda"] = "ARS"
    payload.setdefault("costo_fijo", {"monto": None, "periodo": None})
    payload.setdefault("productos_mix", [])
    payload.setdefault("productos_cv", [])
    payload["productos_pv"] = merge_pv(payload.get("productos_pv", []), extracted_pv)
    repository.save_payload(output_path, payload)
    return payload
