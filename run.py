from pathlib import Path
import shutil

from src.controllers.generate_base_scenario_controller import run_generate_base_scenario
from src.infrastructure.json.scenario_json_repository import JsonScenarioRepository
from src.infrastructure.pdfplumper.price_list_extractor import PdfPlumberPriceExtractor
from src.interface_adapters.presenters.console_generate_base_scenario_presenter import (
    ConsoleGenerateBaseScenarioPresenter,
)

PDF_PATH = Path("data/ABRIL 2026 MADYPACK.pdf")
OUTPUT_PATH = Path("data/escenario_base_original.json")
FALLBACK_TEMPLATE_PATH = Path("data/escenario_base.json")


def ensure_output_template_exists() -> None:
    if OUTPUT_PATH.exists():
        return
    if not FALLBACK_TEMPLATE_PATH.exists():
        raise FileNotFoundError(
            f"No existe plantilla: {OUTPUT_PATH} ni fallback {FALLBACK_TEMPLATE_PATH}."
        )
    shutil.copyfile(FALLBACK_TEMPLATE_PATH, OUTPUT_PATH)


def main() -> None:
    ensure_output_template_exists()
    lines = run_generate_base_scenario(
        pdf_path=PDF_PATH,
        output_path=OUTPUT_PATH,
        extractor=PdfPlumberPriceExtractor(),
        repository=JsonScenarioRepository(),
        presenter=ConsoleGenerateBaseScenarioPresenter(),
    )
    for line in lines:
        print(line)


if __name__ == "__main__":
    main()
