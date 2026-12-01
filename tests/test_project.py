"""Tests for adapters, validation, analytics and export."""

import csv
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from adapters.base import DataAdapter
from adapters.csv_adapter import CSVAdapter
from adapters.json_adapter import JSONAdapter
from adapters.xml_adapter import XMLAdapter
from models.product import Product
from services.analyzer import DataAnalyzer
from services.exporter import DataExporter
from services.importer import DataImporter

BASE_DIR = Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    """Verify the complete import and analysis pipeline."""

    def setUp(self):
        self.raw = {"product_id": "1", "name": " Laptop ", "price": "1200", "category": " Electronics "}

    def test_normalization(self):
        result = DataAdapter.validate_product(self.raw)
        self.assertEqual(result, {"product_id": 1, "name": "Laptop", "price": 1200.0, "category": "Electronics"})
        self.assertEqual(self.raw["name"], " Laptop ")
        self.assertIs(type(result["price"]), float)

    def test_missing_field(self):
        del self.raw["price"]
        with self.assertRaises(KeyError):
            DataAdapter.validate_product(self.raw)

    def test_invalid_values(self):
        cases = {"product_id": [True, 0, -1, 2.5, "abc", None], "price": [True, -1, "inf", "nan", "abc", 10**400], "name": ["", "   ", 12], "category": [None, " ", 12]}
        for field, values in cases.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    with self.assertRaises((ValueError, TypeError)):
                        DataAdapter.validate_product({**self.raw, field: value})

    def test_all_adapters(self):
        for cls, extension, count in [(CSVAdapter, "csv", 5), (JSONAdapter, "json", 3), (XMLAdapter, "xml", 3)]:
            with self.subTest(extension=extension):
                adapter = cls(BASE_DIR / f"data/products.{extension}")
                products = DataImporter().import_data(adapter)
                self.assertEqual(len(products), count)
                self.assertTrue(all(isinstance(p, Product) and type(p.price) is float and type(p.product_id) is int for p in products))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertLogs("services.importer", level="ERROR"):
                with self.assertRaises(FileNotFoundError):
                    DataImporter().import_data(JSONAdapter(Path(directory) / "missing.json"))

    def test_invalid_json_and_xml(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken"
            for cls, contents, error in [(JSONAdapter, "{", json.JSONDecodeError), (JSONAdapter, "{}", ValueError), (XMLAdapter, "<products>", ET.ParseError)]:
                with self.subTest(contents=contents):
                    path.write_text(contents, encoding="utf-8")
                    with self.assertRaises(error):
                        cls(path).get_data()

    def test_analyzer(self):
        products = [Product(1, "A", 10.0, "X"), Product(2, "B", 20.0, "Y")]
        analyzer = DataAnalyzer()
        self.assertEqual(analyzer.calculate_total_value(products), 30.0)
        self.assertEqual(analyzer.calculate_average_price(products), 15.0)
        self.assertIs(analyzer.get_most_expensive(products), products[1])
        self.assertEqual(analyzer.group_by_category(products), {"X": [products[0]], "Y": [products[1]]})
        self.assertEqual(analyzer.calculate_average_price([]), 0.0)
        self.assertIsNone(analyzer.get_most_expensive([]))

    def test_exports(self):
        exporter = DataExporter()
        report = exporter.build_report([Product(1, "A", 10.0, "X")])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            exporter.export_csv(report, path / "a.csv")
            exporter.export_json(report, path / "a.json")
            exporter.export_xml(report, path / "a.xml")
            with (path / "a.csv").open(newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual([row["section"] for row in rows], ["total_value", "average_price", "most_expensive", "group"])
            self.assertEqual(json.loads((path / "a.json").read_text()), report)
            root = ET.parse(path / "a.xml").getroot()
            self.assertEqual(root.findtext("total_value"), "10.0")
            self.assertEqual(root.findtext("groups/group/product/name"), "A")


if __name__ == "__main__":
    unittest.main()
