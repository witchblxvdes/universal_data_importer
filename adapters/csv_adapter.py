"""CSV product adapter."""

import csv
from adapters.base import DataAdapter


class CSVAdapter(DataAdapter):
    """Read products from CSV files."""

    def read_data(self) -> list[dict]:
        """Read CSV rows as raw dictionaries."""
        products = []
        with self.path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            if reader.fieldnames is None:
                raise ValueError("CSV header is missing.")
            for product in reader:
                if None in product:
                    raise ValueError("CSV row contains extra columns.")
                products.append(product)
        return products
