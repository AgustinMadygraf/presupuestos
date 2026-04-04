"""
Path: src/use_cases/ports.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Protocol, TypedDict

from src.entities.producto_pv import ProductoPV
from src.use_cases.generate_base_scenario_result import GenerateBaseScenarioResult


class ScenarioPayload(TypedDict):
    metadata: Dict[str, object]
    moneda: object
    costo_fijo: Dict[str, object]
    productos_mix: List[Dict[str, object]]
    productos_pv: List[ProductoPV]
    productos_cv: List[Dict[str, object]]


class PriceExtractorPort(Protocol):
    def extract_pv_entries(self, pdf_path: Path) -> List[ProductoPV]:
        ...


class ScenarioRepositoryPort(Protocol):
    def load_payload(self, output_path: Path) -> ScenarioPayload:
        ...

    def save_payload(self, output_path: Path, payload: ScenarioPayload) -> None:
        ...


class GenerateBaseScenarioPresenterPort(Protocol):
    def present(self, result: GenerateBaseScenarioResult) -> List[str]:
        ...
