"""
Path: src/controllers/generate_base_scenario_controller.py
"""

from __future__ import annotations

from pathlib import Path
from typing import List

from src.use_cases.generate_base_scenario import generate_base_scenario
from src.use_cases.ports import (
    GenerateBaseScenarioPresenterPort,
    PriceExtractorPort,
    ScenarioRepositoryPort,
)


def run_generate_base_scenario(
    pdf_path: Path,
    output_path: Path,
    extractor: PriceExtractorPort,
    repository: ScenarioRepositoryPort,
    presenter: GenerateBaseScenarioPresenterPort,
) -> List[str]:
    result = generate_base_scenario(
        pdf_path=pdf_path,
        output_path=output_path,
        extractor=extractor,
        repository=repository,
    )
    return presenter.present(result)

