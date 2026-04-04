from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import pdfplumber

PDF_PATH = Path("data/ABRIL 2026 MADYPACK.pdf")
OUTPUT_PATH = Path("data/escenario_base.json")

SECTION_RE = re.compile(r"^(MARRON|BLANCA)\s+(SIN MANIJA|CON MANIJA)\b")
ROW_RE = re.compile(r"^(\d+)\s+(\d+)\s+(\d+)\s+\$([\d.,]+)")


def parse_decimal_es(value: str) -> Decimal:
    normalized = value.replace(".", "").replace(",", ".")
    try:
        return Decimal(normalized)
    except InvalidOperation as exc:
        raise ValueError(f"No se pudo parsear el precio '{value}'") from exc


def code_from_dimensions(ancho: str, fuelle: str, largo: str) -> str:
    return f"{int(ancho):02d}{int(fuelle):02d}{int(largo):02d}"


def extract_pv_entries(pdf_path: Path) -> List[Dict[str, object]]:
    entries: List[Dict[str, object]] = []
    current_color = None
    current_tipo = None

    with pdfplumber.open(str(pdf_path)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            for raw_line in text.splitlines():
                line = raw_line.strip()
                section_match = SECTION_RE.match(line)
                if section_match:
                    color_raw, tipo_raw = section_match.groups()
                    current_color = "BLANCO" if color_raw == "BLANCA" else "MARRON"
                    current_tipo = "SIN_MANIJA" if tipo_raw == "SIN MANIJA" else "CON_MANIJA"
                    continue

                row_match = ROW_RE.match(line)
                if not row_match or current_color is None or current_tipo is None:
                    continue

                ancho, fuelle, largo, pv_raw = row_match.groups()
                entries.append(
                    {
                        "codigo": code_from_dimensions(ancho, fuelle, largo),
                        "color": current_color,
                        "tipo_bolsa": current_tipo,
                        "pv": float(parse_decimal_es(pv_raw)),
                    }
                )

    return entries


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


def default_payload() -> Dict[str, object]:
    return {
        "metadata": {"version": 1, "descripcion": "Extraido de ABRIL 2026 MADYPACK.pdf"},
        "moneda": "ARS",
        "costo_fijo": {"monto": None, "periodo": None},
        "productos_mix": [],
        "productos_pv": [],
        "productos_cv": [],
    }


def dump_payload_with_compact_mix(payload: Dict[str, object]) -> str:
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


def main() -> None:
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"No existe el PDF: {PDF_PATH}")

    extracted_pv = extract_pv_entries(PDF_PATH)
    if not extracted_pv:
        raise RuntimeError("No se extrajeron filas de precios del PDF.")

    if OUTPUT_PATH.exists():
        with OUTPUT_PATH.open("r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        payload = default_payload()

    payload.setdefault("metadata", {})
    payload["metadata"]["version"] = 1
    payload["metadata"]["descripcion"] = "Extraido de ABRIL 2026 MADYPACK.pdf"
    payload["moneda"] = "ARS"
    payload.setdefault("costo_fijo", {"monto": None, "periodo": None})
    payload.setdefault("productos_mix", [])
    payload.setdefault("productos_cv", [])
    payload["productos_pv"] = merge_pv(payload.get("productos_pv", []), extracted_pv)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        f.write(dump_payload_with_compact_mix(payload))
        f.write("\n")

    print(f"OK: {len(extracted_pv)} precios extraidos desde {PDF_PATH}")
    print(f"OK: archivo actualizado -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
