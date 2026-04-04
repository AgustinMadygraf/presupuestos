"""
Path: src/infrastructure/json/scenario_json_repository.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple, cast

from src.entities.producto_pv import ProductoPV
from src.use_cases.ports import ScenarioPayload


def default_payload() -> ScenarioPayload:
    return {
        "metadata": {"version": 1, "descripcion": "Extraido de ABRIL 2026 MADYPACK.pdf"},
        "moneda": "ARS",
        "costo_fijo": {"monto": None, "periodo": None},
        "productos_mix": [],
        "productos_pv": [],
        "productos_cv": [],
    }


def normalize_loaded_payload(raw_payload: Dict[str, object]) -> ScenarioPayload:
    productos_pv_raw = raw_payload.get("productos_pv", [])
    if not isinstance(productos_pv_raw, list):
        raise ValueError("productos_pv invalido: debe ser una lista.")
    productos_pv = []
    for index, item in enumerate(productos_pv_raw):
        if not isinstance(item, dict):
            raise ValueError(
                f"productos_pv[{index}] invalido: se esperaba objeto y se recibio {type(item).__name__}."
            )
        try:
            productos_pv.append(ProductoPV.from_raw(item))
        except ValueError as exc:
            raise ValueError(f"productos_pv[{index}] invalido: {exc}") from exc

    return {
        "metadata": cast(Dict[str, object], raw_payload.get("metadata", {})),
        "moneda": raw_payload.get("moneda"),
        "costo_fijo": cast(Dict[str, object], raw_payload.get("costo_fijo", {})),
        "productos_mix": cast(List[Dict[str, object]], raw_payload.get("productos_mix", [])),
        "productos_pv": productos_pv,
        "productos_cv": cast(List[Dict[str, object]], raw_payload.get("productos_cv", [])),
    }


def load_payload(output_path: Path) -> ScenarioPayload:
    if output_path.exists():
        with output_path.open("r", encoding="utf-8") as f:
            raw_payload = cast(Dict[str, object], json.load(f))
            return normalize_loaded_payload(raw_payload)
    return default_payload()


def to_serializable_payload(payload: ScenarioPayload) -> Dict[str, object]:
    serializable = dict(payload)
    serializable["productos_pv"] = [item.to_raw() for item in payload["productos_pv"]]
    return serializable


def dump_payload_compact_arrays(payload: ScenarioPayload) -> str:
    serializable_payload = to_serializable_payload(payload)

    def compact_array(array_key: str, items: object) -> Tuple[str, str]:
        lines = []
        for item in items if isinstance(items, list) else []:
            compact_item = json.dumps(item, ensure_ascii=False, separators=(",", ":"))
            lines.append(f"    {compact_item}")
        array_json = "[\n" + ",\n".join(lines) + "\n  ]" if lines else "[]"
        placeholder = f"__{array_key.upper()}_COMPACT__"
        return placeholder, array_json

    compact_targets = ("productos_mix", "productos_pv", "productos_cv")
    serializable = dict(serializable_payload)
    replacements: Dict[str, str] = {}
    for key in compact_targets:
        placeholder, array_json = compact_array(key, serializable_payload.get(key, []))
        serializable[key] = placeholder
        replacements[f'"{placeholder}"'] = array_json

    text = json.dumps(serializable, ensure_ascii=False, indent=2)
    for token, replacement in replacements.items():
        text = text.replace(token, replacement)
    return text


def save_payload(output_path: Path, payload: ScenarioPayload) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        f.write(dump_payload_compact_arrays(payload))
        f.write("\n")


class JsonScenarioRepository:
    def load_payload(self, output_path: Path) -> ScenarioPayload:
        return load_payload(output_path)

    def save_payload(self, output_path: Path, payload: ScenarioPayload) -> None:
        save_payload(output_path, payload)
