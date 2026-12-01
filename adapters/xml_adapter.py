"""XML product adapter."""

import xml.etree.ElementTree as ET
from adapters.base import DataAdapter


class XMLAdapter(DataAdapter):
    """Read products from XML files."""

    def read_data(self) -> list[dict[str, str | None]]:
        """Convert XML product elements into raw dictionaries."""
        tree = ET.parse(self.path)
        root = tree.getroot()
        if root.tag != "products":
            raise ValueError("Expected a products root element.")
        products = []
        for product in root:
            if product.tag != "product":
                raise ValueError("Expected a product element.")
            products.append({
                "product_id": product.findtext("product_id"),
                "name": product.findtext("name"),
                "price": product.findtext("price"),
                "category": product.findtext("category"),
            })
        return products
