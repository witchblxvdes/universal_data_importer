"""Shared adapter interface and product validation."""

import math
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TypedDict


class ProductData(TypedDict):
    """Normalized product fields."""

    product_id: int
    name: str
    price: float
    category: str


class DataAdapter(ABC):
    """Read and normalize products independently of the source format."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    @abstractmethod
    def read_data(self) -> object:
        """Read raw data from the source."""

    def get_data(self) -> list[ProductData]:
        """Read and validate all products using a common algorithm."""
        raw_data = self.read_data()
        if not isinstance(raw_data, list):
            raise ValueError("Expected a list of products.")

        validated_products = []
        for index, product in enumerate(raw_data, start=1):
            try:
                validated_products.append(self.validate_product(product))
            except (KeyError, ValueError, TypeError) as error:
                raise ValueError(f"Product {index}: {error}") from error
        return validated_products

    @staticmethod
    def validate_product(product: object) -> ProductData:
        """Check required fields and return a new normalized dictionary."""
        if not isinstance(product, dict):
            raise TypeError("Product must be a dictionary.")

        required_fields = ("product_id", "name", "price", "category")
        for field in required_fields:
            if field not in product:
                raise KeyError(f"Missing field {field}.")
            if product[field] is None:
                raise ValueError(f"Field {field} can't be None.")

        product_id = product["product_id"]
        if not isinstance(product_id, (int, str)) or isinstance(product_id, bool):
            raise ValueError("Product ID must be int or str.")
        try:
            product_id = int(product_id)
        except ValueError as error:
            raise ValueError("Product ID must be an integer.") from error
        if product_id <= 0:
            raise ValueError("Product ID must be greater than zero.")

        price = product["price"]
        if not isinstance(price, (int, float, str)) or isinstance(price, bool):
            raise ValueError("Price must be int, float or str.")
        try:
            price = float(price)
        except (ValueError, OverflowError) as error:
            raise ValueError("Price must be a valid number.") from error
        if price < 0 or not math.isfinite(price):
            raise ValueError("Price must be finite and non-negative.")

        normalized_fields: dict[str, str] = {}
        for field in ("name", "category"):
            value = product[field]
            if not isinstance(value, str):
                raise TypeError(f"Field '{field}' must be a string.")
            value = value.strip()
            if not value:
                raise ValueError(f"Field '{field}' can't be empty.")
            normalized_fields[field] = value

        return {
            "product_id": product_id,
            "name": normalized_fields["name"],
            "price": price,
            "category": normalized_fields["category"],
        }
