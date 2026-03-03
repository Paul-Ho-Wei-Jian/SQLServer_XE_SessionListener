"""
CSVExporter.py
--------------
Defines the CSVExporter class for writing data to CSV files.

Responsibilities:
  - Accept a list of dictionaries and a set of headers
  - Write rows to a named CSV file within a configurable output directory
  - Handle missing data and I/O errors gracefully
"""
import csv
import os


class CSVExporter:
    def __init__(self, output_dir: str = "."):
        # Encapsulates configuration for where exports should be saved
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def save(self, data: list[dict], filename: str, headers: list[str]) -> None:
        """Generic method to export a list of dictionaries to a CSV file."""
        if not data:
            print(f"No data to save for {filename}.")
            return

        filepath = os.path.join(self.output_dir, filename)

        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
            print(f"\nSuccessfully saved {len(data)} rows to [{filepath}]")
        except IOError as e:
            print(f"Failed to write to {filepath}: {e}")
