"""
db_connector.py
---------------
Defines the DatabaseConnector class for Microsoft SQL Server integration.

Responsibilities:
  - Manage connection lifecycle (connect / disconnect) via pyodbc
  - Query schema metadata from INFORMATION_SCHEMA.COLUMNS
  - Query SQL event data from Extended Events (.xel) files

Credentials are loaded from environment variables (see .env).
"""
import os

import pyodbc


class DatabaseConnector:
    def __init__(self):
        self.server = os.getenv("DB_SERVER")
        self.database = os.getenv("DB_NAME")
        self.username = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.driver = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
        self.connection = None

    # ------------------------------------------------------------------
    # Connection management
    # ------------------------------------------------------------------

    def connect(self):
        """Open a connection to SQL Server using the stored settings."""
        connection_string = (
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"UID={self.username};"
            f"PWD={self.password};"
            "TrustServerCertificate=yes;"
        )
        try:
            self.connection = pyodbc.connect(connection_string)
            print(f"\nConnected to [{self.database}] on [{self.server}]")
        except pyodbc.Error as e:
            print(f"Connection failed: {e}")
            raise

    def disconnect(self):
        """Close the database connection if it is open."""
        if self.connection:
            self.connection.close()
            self.connection = None
            print("\nDisconnected from the database.")

    # ------------------------------------------------------------------
    # Metadata queries
    # ------------------------------------------------------------------

    def get_metadata(self):

        # Returns: list[dict]: Each dict contains the keys:

        if not self.connection:
            raise ConnectionError(
                "No active database connection. Call connect() first."
            )

        query = """
            SELECT
                TABLE_CATALOG   AS Database_name,
                TABLE_SCHEMA    AS Schema_name,
                TABLE_NAME      AS table_name,
                COLUMN_NAME     AS column_name,
                DATA_TYPE       AS Data_type
            FROM INFORMATION_SCHEMA.COLUMNS
            ORDER BY TABLE_SCHEMA, TABLE_NAME, ORDINAL_POSITION
        """

        cursor = self.connection.cursor()
        cursor.execute(query)

        columns = [desc[0] for desc in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

        cursor.close()
        return rows

    # ------------------------------------------------------------------
    # Event data queries
    # ------------------------------------------------------------------

    def get_event_data(self):

        # Returns: list[dict]: Each dict contains the keys:

        if not self.connection:
            raise ConnectionError(
                "No active database connection. Call connect() first."
            )

        query = """
            WITH EventData AS
            (
                SELECT
                    CAST(event_data AS XML) AS event_xml
                FROM sys.fn_xe_file_target_read_file
                (
                    N'/var/opt/mssql/log/CaptureUserSql*.xel',
                    NULL,
                    NULL,
                    NULL
                )
            )
            SELECT
                event_xml.value('(event/@timestamp)[1]', 'datetime2(3)') AS [timestamp],
                event_xml.value('(event/action[@name="username"]/value)[1]', 'nvarchar(256)') AS [username],
                event_xml.value('(event/action[@name="sql_text"]/value)[1]', 'nvarchar(max)') AS [sql_statement]
            FROM EventData
            ORDER BY [timestamp] DESC;
        """

        cursor = self.connection.cursor()
        cursor.execute(query)

        columns = [desc[0] for desc in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]

        cursor.close()
        return rows