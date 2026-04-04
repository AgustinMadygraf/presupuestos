"""
Path: src/use_cases/generate_base_scenario_result.py
"""    

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class GenerateBaseScenarioResult:
    pdf_path: Path
    output_path: Path
    total_productos_pv: int
    completados_pv: int
    faltantes_pv: int
    pv_coverage: float

