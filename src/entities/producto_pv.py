"""
Path: src/entities/producto_pv.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple


@dataclass(frozen=True)
class ProductoPV:
    codigo: str
    color: str
    tipo_bolsa: str
    pv: Optional[float]

    @staticmethod
    def normalize_codigo(value: object) -> str:
        digits = "".join(ch for ch in str(value).strip() if ch.isdigit())
        if not digits:
            return str(value).strip()
        return digits.zfill(6)

    @staticmethod
    def normalize_color(value: object) -> str:
        token = str(value).strip().upper()
        if token == "BLANCA":
            return "BLANCO"
        return token

    @staticmethod
    def normalize_tipo_bolsa(value: object) -> str:
        token = str(value).strip().upper().replace(" ", "_")
        if token in {"CONMANIJA", "CON-MANIJA"}:
            return "CON_MANIJA"
        if token in {"SINMANIJA", "SIN-MANIJA"}:
            return "SIN_MANIJA"
        return token

    @classmethod
    def from_raw(cls, item: Dict[str, object]) -> "ProductoPV":
        return cls(
            codigo=cls.normalize_codigo(item["codigo"]),
            color=cls.normalize_color(item["color"]),
            tipo_bolsa=cls.normalize_tipo_bolsa(item["tipo_bolsa"]),
            pv=item.get("pv"),  # type: ignore[arg-type]
        )

    def to_raw(self) -> Dict[str, object]:
        return {
            "codigo": self.codigo,
            "color": self.color,
            "tipo_bolsa": self.tipo_bolsa,
            "pv": self.pv,
        }

    def key(self) -> Tuple[str, str, str]:
        return (self.codigo, self.color, self.tipo_bolsa)

