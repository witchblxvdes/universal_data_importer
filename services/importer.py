"""Import validated data into product objects."""

import csv
import logging
import xml.etree.ElementTree as ET
from adapters.base import DataAdapter
from models.product import Product

logger = logging.getLogger(__name__)


class DataImporter:
    """Import products through any compatible adapter."""

    def import_data(self, adapter: DataAdapter) -> list[Product]:
        """Import a complete file or log and propagate an error."""
        try:
            products = [Product(**data) for data in adapter.get_data()]
        except (OSError, ValueError, TypeError, csv.Error, ET.ParseError) as error:
            logger.error("Failed to import %s: %s", adapter.path, error)
            raise
        logger.info("Imported %d products from %s", len(products), adapter.path)
        return products
