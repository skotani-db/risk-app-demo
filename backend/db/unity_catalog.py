"""
Unity Catalog Connection Module
Handles queries to Delta Lake tables via Databricks SQL
"""

import os
from typing import Optional
from databricks import sql
from databricks.sdk import WorkspaceClient
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class UnityCatalogConnection:
    """
    Unity Catalog connection manager
    Provides access to Delta Lake tables through Databricks SQL
    """

    def __init__(self):
        self.server_hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
        self.http_path = os.getenv("DATABRICKS_HTTP_PATH")
        self.access_token = os.getenv("DATABRICKS_TOKEN")

        # Initialize Workspace Client for SDK operations
        try:
            self.workspace_client = WorkspaceClient()
        except Exception as e:
            logger.warning(f"WorkspaceClient initialization failed: {e}")
            self.workspace_client = None

    @contextmanager
    def get_connection(self):
        """Get a Databricks SQL connection with automatic cleanup"""
        conn = None
        try:
            conn = sql.connect(
                server_hostname=self.server_hostname,
                http_path=self.http_path,
                access_token=self.access_token
            )
            yield conn
        except Exception as e:
            logger.error(f"Unity Catalog connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def execute_query(self, query: str) -> list[dict]:
        """
        Execute a SELECT query and return results as list of dicts
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query)
                columns = [desc[0] for desc in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                return results

    def execute_query_with_params(self, query: str, params: dict) -> list[dict]:
        """
        Execute a parameterized query
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                columns = [desc[0] for desc in cursor.description]
                results = []
                for row in cursor.fetchall():
                    results.append(dict(zip(columns, row)))
                return results


# Global instance
unity_catalog = UnityCatalogConnection()


# Convenience functions for common queries

def get_table_lineage(table_name: str) -> list[dict]:
    """Get table lineage from system.access.table_lineage"""
    query = f"""
        SELECT source_table_full_name, target_table_full_name,
               created_by, created_at
        FROM system.access.table_lineage
        WHERE target_table_full_name LIKE '%{table_name}%'
           OR source_table_full_name LIKE '%{table_name}%'
        ORDER BY created_at DESC
        LIMIT 100
    """
    return unity_catalog.execute_query(query)


def get_audit_log(hours: int = 1, table_pattern: Optional[str] = None) -> list[dict]:
    """Get audit log from system.access.audit"""
    query = f"""
        SELECT user_name, action_name, request_params, event_time
        FROM system.access.audit
        WHERE event_time > current_timestamp() - INTERVAL {hours} HOUR
    """

    if table_pattern:
        query += f" AND request_params LIKE '%{table_pattern}%'"

    query += " ORDER BY event_time DESC LIMIT 1000"
    return unity_catalog.execute_query(query)


def get_table_history(catalog: str, schema: str, table: str) -> list[dict]:
    """Get Delta table history"""
    query = f"""
        DESCRIBE HISTORY {catalog}.{schema}.{table}
        LIMIT 50
    """
    return unity_catalog.execute_query(query)


def query_table_at_timestamp(catalog: str, schema: str, table: str, timestamp: str, limit: int = 100) -> list[dict]:
    """Query table at specific timestamp (time travel)"""
    query = f"""
        SELECT * FROM {catalog}.{schema}.{table}
        TIMESTAMP AS OF '{timestamp}'
        LIMIT {limit}
    """
    return unity_catalog.execute_query(query)


def query_table_at_version(catalog: str, schema: str, table: str, version: int, limit: int = 100) -> list[dict]:
    """Query table at specific version"""
    query = f"""
        SELECT * FROM {catalog}.{schema}.{table}
        VERSION AS OF {version}
        LIMIT {limit}
    """
    return unity_catalog.execute_query(query)


# Gold layer queries

def get_gold_pnl_by_desk(desk: Optional[str] = None) -> list[dict]:
    """Get PnL by desk from gold layer"""
    query = """
        SELECT desk, book, ccy, pnl_usd, delta_usd, vega_usd, cs01_usd, as_of
        FROM risk_demo.gold.gold_pnl_by_desk
    """

    if desk:
        query += f" WHERE desk = '{desk}'"

    query += " ORDER BY pnl_usd DESC"
    return unity_catalog.execute_query(query)


def get_gold_greeks_enriched(desk: Optional[str] = None, limit: int = 1000) -> list[dict]:
    """Get enriched Greeks from gold layer"""
    query = """
        SELECT position_id, desk, book, instrument_name, ccy,
               delta_usd, vega_usd, cs01_usd, pnl_usd
        FROM risk_demo.gold.gold_greeks_enriched
    """

    if desk:
        query += f" WHERE desk = '{desk}'"

    query += f" ORDER BY pnl_usd DESC LIMIT {limit}"
    return unity_catalog.execute_query(query)


def get_gold_var_summary(desk: Optional[str] = None) -> list[dict]:
    """Get VaR summary from gold layer"""
    query = """
        SELECT desk, var_99_1d, calc_time
        FROM risk_demo.gold.gold_var_summary
    """

    if desk:
        query += f" WHERE desk = '{desk}'"

    query += " ORDER BY var_99_1d DESC"
    return unity_catalog.execute_query(query)


# Pipeline monitoring queries

def get_dlt_expectations() -> list[dict]:
    """Get DLT data quality expectations"""
    query = """
        SELECT name, dataset, passed_records, failed_records
        FROM system.storage.dlt_expectations
        WHERE timestamp > current_timestamp() - INTERVAL 24 HOUR
        ORDER BY timestamp DESC
        LIMIT 100
    """
    try:
        return unity_catalog.execute_query(query)
    except Exception as e:
        logger.warning(f"DLT expectations query failed: {e}")
        return []


def get_pipeline_status() -> list[dict]:
    """Get pipeline run status (would use Databricks REST API in production)"""
    # This is a placeholder - actual implementation would use REST API
    return [
        {
            "pipeline": "bronze_to_silver",
            "status": "RUNNING",
            "lag_seconds": 2.3,
            "records": 12341
        },
        {
            "pipeline": "silver_to_gold",
            "status": "RUNNING",
            "lag_seconds": 18.0,
            "records": 9800
        }
    ]
