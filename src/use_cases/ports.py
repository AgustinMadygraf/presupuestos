"""
Path: src/use_cases/ports.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Protocol


class PriceExtractorPort(Protocol):
    def extract_pv_entries(self, pdf_path: Path) -> List[Dict[str, object]]:
        ...


class ScenarioRepositoryPort(Protocol):
    def load_payload(self, output_path: Path) -> Dict[str, object]:
        ...

    def save_payload(self, output_path: Path, payload: Dict[str, object]) -> None:
        ...
