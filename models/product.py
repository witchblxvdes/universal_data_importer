"""Product model."""


class Product:
    """Represent a normalized product."""

    def __init__(self, product_id: int, name: str, price: float, category: str) -> None:
        self.product_id = product_id
        self.name = name
        self.price = price
        self.category = category
