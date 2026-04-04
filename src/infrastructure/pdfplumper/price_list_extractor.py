"""
Path: src/infrastructure/pdfplumper/price_list_extractor.py
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List

import pdfplumber
from src.entities.producto_pv import ProductoPV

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


def extract_pv_entries(pdf_path: Path) -> List[ProductoPV]:
    entries: List[ProductoPV] = []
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
                    ProductoPV(
                        codigo=code_from_dimensions(ancho, fuelle, largo),
                        color=current_color,
                        tipo_bolsa=current_tipo,
                        pv=float(parse_decimal_es(pv_raw)),
                    )
                )

    return entries


class PdfPlumberPriceExtractor:
    def extract_pv_entries(self, pdf_path: Path) -> List[ProductoPV]:
        return extract_pv_entries(pdf_path)
