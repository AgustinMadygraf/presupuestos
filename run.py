from pathlib import Path
import shutil

from src.infrastructure.json.scenario_json_repository import JsonScenarioRepository
from src.infrastructure.pdfplumper.price_list_extractor import PdfPlumberPriceExtractor
from src.use_cases.generate_base_scenario import generate_base_scenario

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
    payload = generate_base_scenario(
        PDF_PATH,
        OUTPUT_PATH,
        extractor=PdfPlumberPriceExtractor(),
        repository=JsonScenarioRepository(),
    )
    extracted_count = sum(1 for item in payload["productos_pv"] if item.pv is not None)
    print(f"OK: {extracted_count} precios extraidos desde {PDF_PATH}")
    print(f"OK: archivo actualizado -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
