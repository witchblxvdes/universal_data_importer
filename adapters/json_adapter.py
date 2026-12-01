"""JSON product adapter."""

import json
from adapters.base import DataAdapter


class JSONAdapter(DataAdapter):
    """Read products from JSON files."""

    def read_data(self) -> object:
        """Read the raw JSON structure."""
        with self.path.open("r", encoding="utf-8") as file:
            return json.load(file)
