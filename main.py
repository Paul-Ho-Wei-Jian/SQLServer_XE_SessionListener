"""
main.py
-------
Entry point for the SQL Server Integration Tool.

Orchestrates the end-to-end workflow:
  1. Connects to a SQL Server database using credentials from .env
  2. Extracts schema metadata via INFORMATION_SCHEMA.COLUMNS
  3. Extracts SQL event data via Extended Events (.xel files)
  4. Exports each dataset to a separate CSV file

Dependencies: db_connector.DatabaseConnector, CSVExporter.CSVExporter
"""
from dotenv import load_dotenv
from db_connector import DatabaseConnector
from CSVExporter import CSVExporter
import csv

def main():
    # Load environment variables from .env file
    load_dotenv()

    connector = DatabaseConnector()
    exporter = CSVExporter(output_dir=".") # Output to current folder

    try:
        connector.connect()

        # 1. Fetch and process Database Metadata
        metadata = connector.get_metadata()
        metadata_headers = ["Database_name", "Schema_name", "table_name", "column_name", "Data_type"]
        exporter.save(metadata, "metadata_export.csv", metadata_headers)

        print("-" * 80)

        # 2. Fetch and process SQL Event Data
        event_data = connector.get_event_data()
        event_headers = ["timestamp", "username", "sql_statement"]
        exporter.save(event_data, "event_data_export.csv", event_headers)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        connector.disconnect()

if __name__ == "__main__":
    main()
