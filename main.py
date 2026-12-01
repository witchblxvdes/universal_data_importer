"""Run the Universal Data Importer demonstration."""

import csv
import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from adapters.csv_adapter import CSVAdapter
from adapters.json_adapter import JSONAdapter
from adapters.xml_adapter import XMLAdapter
from services.importer import DataImporter
from services.exporter import DataExporter
from models.product import Product

BASE_DIR = Path(__file__).resolve().parent


def main() -> int:
    """Import all sample files, analyze products and export reports."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    adapters = (
        CSVAdapter(BASE_DIR / "data/products.csv"),
        JSONAdapter(BASE_DIR / "data/products.json"),
        XMLAdapter(BASE_DIR / "data/products.xml"),
    )
    importer = DataImporter()
    exporter = DataExporter()
    products: list[Product] = []
    try:
        for adapter in adapters:
            products.extend(importer.import_data(adapter))
        report = exporter.build_report(products)
        exporter.export_csv(report, BASE_DIR / "output/analysis.csv")
        exporter.export_json(report, BASE_DIR / "output/analysis.json")
        exporter.export_xml(report, BASE_DIR / "output/analysis.xml")
    except (OSError, ValueError, TypeError, csv.Error, ET.ParseError) as error:
        logging.error("Pipeline stopped: %s", error)
        return 1
    print(f"Products: {len(products)}")
    print(f"Total value: {report['total_value']:.2f}")
    print(f"Average price: {report['average_price']:.2f}")
    expensive = report["most_expensive"]
    if expensive is not None:
        print(f"Most expensive: {expensive['name']} ({expensive['price']:.2f})")
    for category, group in report["groups"].items():
        print(f"{category}: {len(group)} products")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
