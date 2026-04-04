"""
Path: src/infrastructure/json/scenario_json_repository.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple


def default_payload() -> Dict[str, object]:
    return {
        "metadata": {"version": 1, "descripcion": "Extraido de ABRIL 2026 MADYPACK.pdf"},
        "moneda": "ARS",
        "costo_fijo": {"monto": None, "periodo": None},
        "productos_mix": [],
        "productos_pv": [],
        "productos_cv": [],
    }


def load_payload(output_path: Path) -> Dict[str, object]:
    if output_path.exists():
        with output_path.open("r", encoding="utf-8") as f:
            return json.load(f)
    return default_payload()


def dump_payload_compact_arrays(payload: Dict[str, object]) -> str:
    def compact_array(array_key: str, items: object) -> Tuple[str, str]:
        lines = []
        for item in items if isinstance(items, list) else []:
            compact_item = json.dumps(item, ensure_ascii=False, separators=(",", ":"))
            lines.append(f"    {compact_item}")
        array_json = "[\n" + ",\n".join(lines) + "\n  ]" if lines else "[]"
        placeholder = f"__{array_key.upper()}_COMPACT__"
        return placeholder, array_json

    compact_targets = ("productos_mix", "productos_pv", "productos_cv")
    serializable = dict(payload)
    replacements: Dict[str, str] = {}
    for key in compact_targets:
        placeholder, array_json = compact_array(key, payload.get(key, []))
        serializable[key] = placeholder
        replacements[f'"{placeholder}"'] = array_json

    text = json.dumps(serializable, ensure_ascii=False, indent=2)
    for token, replacement in replacements.items():
        text = text.replace(token, replacement)
    return text


def save_payload(output_path: Path, payload: Dict[str, object]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        f.write(dump_payload_compact_arrays(payload))
        f.write("\n")


class JsonScenarioRepository:
    def load_payload(self, output_path: Path) -> Dict[str, object]:
        return load_payload(output_path)

    def save_payload(self, output_path: Path, payload: Dict[str, object]) -> None:
        save_payload(output_path, payload)
