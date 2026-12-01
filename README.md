# Universal Data Importer

A Python project demonstrating the Adapter and Template Method patterns by importing products from CSV, JSON and XML files, validating them, analyzing them and exporting a common report.

## Requirements and usage

Python 3.10+; no external dependencies.

Run from the project directory:

```bash
python main.py
python -m unittest discover -v
```

The sample files contain 11 products. Reports are written to `output/analysis.csv`, `output/analysis.json` and `output/analysis.xml`. Running the program again overwrites these reports.

## Architecture

- `models/product.py`: product model.
- `adapters/`: format-specific raw readers and shared validation in `DataAdapter`.
- `services/importer.py`: converts validated dictionaries into `Product` objects.
- `services/analyzer.py`: total value, average price, most expensive product and category grouping.
- `services/exporter.py`: exports a common analysis report in three formats.
- `main.py`: orchestrates the pipeline and configures logging.
- `tests/`: standard-library unit tests.

`read_data()` reads raw input; `get_data()` is the common public operation that validates and normalizes it. To support a new format, inherit from `DataAdapter`, implement `read_data()` and supply the new adapter to the importer. No analyzer changes are needed.

## Validation and error handling

All four product fields are required. IDs must be positive integers, prices finite non-negative numbers, and names and categories non-empty strings. Leading and trailing whitespace is removed. Boolean values are not accepted as numbers. The original dictionaries are not modified. A bad product rejects the entire file; import failures are logged and the demonstration stops with a nonzero exit code. For empty collections the total and average are zero and the most expensive product is absent. Duplicate IDs are not checked because the assignment does not require uniqueness.

The sample uses floating-point prices for consistency with the assignment. For production monetary calculations, consider `Decimal` instead. CSV reports use a section column to distinguish statistics from product rows. JSON and XML preserve nested groups.
