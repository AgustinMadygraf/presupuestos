from pathlib import Path

from src.infrastructure.json.scenario_json_repository import JsonScenarioRepository
from src.infrastructure.pdfplumper.price_list_extractor import PdfPlumberPriceExtractor
from src.use_cases.generate_base_scenario import execute

PDF_PATH = Path("data/ABRIL 2026 MADYPACK.pdf")
OUTPUT_PATH = Path("data/escenario_base.json")


def main() -> None:
    payload = execute(
        PDF_PATH,
        OUTPUT_PATH,
        extractor=PdfPlumberPriceExtractor(),
        repository=JsonScenarioRepository(),
    )
    extracted_count = sum(1 for item in payload.get("productos_pv", []) if item.get("pv") is not None)
    print(f"OK: {extracted_count} precios extraidos desde {PDF_PATH}")
    print(f"OK: archivo actualizado -> {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
