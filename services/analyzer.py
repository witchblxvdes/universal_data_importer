"""Product analytics independent of the source format."""

from models.product import Product


class DataAnalyzer:
    """Calculate statistics for product collections."""

    @staticmethod
    def calculate_total_value(products: list[Product]) -> float:
        """Return the sum of product prices."""
        return sum((product.price for product in products), 0.0)

    @staticmethod
    def calculate_average_price(products: list[Product]) -> float:
        """Return the mean price, or zero for an empty collection."""
        if not products:
            return 0.0
        return DataAnalyzer.calculate_total_value(products) / len(products)

    @staticmethod
    def get_most_expensive(products: list[Product]) -> Product | None:
        """Return the most expensive product, if any."""
        return max(products, key=lambda product: product.price, default=None)

    @staticmethod
    def group_by_category(products: list[Product]) -> dict[str, list[Product]]:
        """Group products by category."""
        groups: dict[str, list[Product]] = {}
        for product in products:
            groups.setdefault(product.category, []).append(product)
        return groups
