# K_Py_Integrationtest

A Python integration tool that connects to a **Microsoft SQL Server** database, extracts schema metadata and SQL event data, and exports each dataset to a separate CSV file.

---

## Project Structure

```
K_Py_Integrationtest/
├── main.py            # Entry point — orchestrates connection, extraction, and export
├── db_connector.py    # DatabaseConnector class — handles all DB operations
├── CSVExporter.py     # CSVExporter class — handles CSV file writing
├── requirements.txt   # Python dependencies
└── .env               # Environment variables (not committed)
```

---

## Classes

### `DatabaseConnector` (`db_connector.py`)
Manages the full lifecycle of a SQL Server connection via `pyodbc`.

| Method | Description |
|---|---|
| `connect()` | Opens a connection using credentials from `.env` |
| `disconnect()` | Closes the active connection |
| `get_metadata()` | Queries `INFORMATION_SCHEMA.COLUMNS` and returns schema metadata |
| `get_event_data()` | Reads SQL Extended Event (`.xel`) files and returns captured SQL statements |

### `CSVExporter` (`CSVExporter.py`)
Handles writing data to disk as CSV files.

| Method | Description |
|---|---|
| `__init__(output_dir)` | Sets the output directory (creates it if it doesn't exist) |
| `save(data, filename, headers)` | Writes a list of dicts to a CSV file with the given headers |

---

## Setup

### 1. Prerequisites
- Python 3.10+
- [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
DB_SERVER=your_server_address
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password
DB_DRIVER=ODBC Driver 17 for SQL Server   # optional, this is the default
```

---

## Usage

```bash
python main.py
```

**Output files generated:**

| File | Contents |
|---|---|
| `metadata_export.csv` | Database schema — database, schema, table, column, data type |
| `event_data_export.csv` | Captured SQL events — timestamp, username, SQL statement |

---

## OOP Design

| Principle | How it's applied |
|---|---|
| **Encapsulation** | Each class manages its own state and exposes only what is needed |
| **Single Responsibility** | `DatabaseConnector` handles data access; `CSVExporter` handles file I/O |
| **Separation of Concerns** | `main.py` acts as the orchestrator and contains no business logic |

---

## Dependencies

| Package | Purpose |
|---|---|
| `pyodbc` | SQL Server connectivity via ODBC |
| `python-dotenv` | Loads credentials from `.env` |
