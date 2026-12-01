"""Export a common analysis report to CSV, JSON and XML."""

import csv
import json
import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TypedDict
from adapters.base import ProductData
from models.product import Product
from services.analyzer import DataAnalyzer

logger = logging.getLogger(__name__)


class AnalysisReport(TypedDict):
    """Serializable analysis results."""

    total_value: float
    average_price: float
    most_expensive: ProductData | None
    groups: dict[str, list[ProductData]]


def product_to_dict(product: Product) -> ProductData:
    """Convert a product object into serializable fields."""
    return {
        "product_id": product.product_id,
        "name": product.name,
        "price": product.price,
        "category": product.category,
    }


class DataExporter:
    """Serialize the same analysis results in three formats."""

    @staticmethod
    def build_report(products: list[Product]) -> AnalysisReport:
        """Build a report using the analyzer's methods."""
        analyzer = DataAnalyzer()
        expensive = analyzer.get_most_expensive(products)
        return {
            "total_value": analyzer.calculate_total_value(products),
            "average_price": analyzer.calculate_average_price(products),
            "most_expensive": product_to_dict(expensive) if expensive else None,
            "groups": {
                category: [product_to_dict(product) for product in group]
                for category, group in analyzer.group_by_category(products).items()
            },
        }

    @staticmethod
    def export_csv(report: AnalysisReport, path: str | Path) -> None:
        """Export report sections as rows with a shared CSV header."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fields = ("section", "value", "product_id", "name", "price", "category")
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerow({"section": "total_value", "value": report["total_value"]})
            writer.writerow({"section": "average_price", "value": report["average_price"]})
            writer.writerow({"section": "most_expensive", **(report["most_expensive"] or {})})
            for group in report["groups"].values():
                for product in group:
                    writer.writerow({"section": "group", **product})
        logger.info("Exported %s", path)

    @staticmethod
    def export_json(report: AnalysisReport, path: str | Path) -> None:
        """Export a JSON report."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(report, file, indent=4, ensure_ascii=False, allow_nan=False)
        logger.info("Exported %s", path)

    @staticmethod
    def _add_product(element: ET.Element, product: ProductData) -> None:
        """Write product fields into an XML element."""
        for key, value in product.items():
            ET.SubElement(element, key).text = str(value)

    @staticmethod
    def export_xml(report: AnalysisReport, path: str | Path) -> None:
        """Export an XML report."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        root = ET.Element("analysis")
        ET.SubElement(root, "total_value").text = str(report["total_value"])
        ET.SubElement(root, "average_price").text = str(report["average_price"])
        expensive = ET.SubElement(root, "most_expensive")
        if report["most_expensive"] is not None:
            DataExporter._add_product(expensive, report["most_expensive"])
        groups = ET.SubElement(root, "groups")
        for category, products in report["groups"].items():
            group = ET.SubElement(groups, "group", name=category)
            for product in products:
                DataExporter._add_product(ET.SubElement(group, "product"), product)
        tree = ET.ElementTree(root)
        ET.indent(tree, space="    ")
        tree.write(path, encoding="utf-8", xml_declaration=True)
        logger.info("Exported %s", path)
