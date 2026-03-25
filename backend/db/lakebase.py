"""
Lakebase (PostgreSQL-compatible) Connection Module
Handles connections to Databricks Lakebase for HTAP operations
"""

import os
from typing import Optional, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class LakebaseConnection:
    """
    Lakebase connection manager
    Provides PostgreSQL-compatible connection to Databricks Lakebase
    """

    def __init__(self):
        self.connection_string = os.getenv("LAKEBASE_JDBC_URL")
        self.pat = os.getenv("LAKEBASE_PAT")

        if not self.connection_string:
            logger.warning("LAKEBASE_JDBC_URL not set - using fallback")

    @contextmanager
    def get_connection(self):
        """Get a database connection with automatic cleanup"""
        conn = None
        try:
            # Parse JDBC URL to PostgreSQL connection string
            # JDBC format: jdbc:postgresql://host:port/database
            # psycopg2 needs: host=host port=port database=database
            if self.connection_string:
                # Remove 'jdbc:' prefix
                url = self.connection_string.replace("jdbc:", "")

                conn = psycopg2.connect(
                    self.connection_string,
                    cursor_factory=RealDictCursor
                )
                yield conn
            else:
                raise Exception("Lakebase connection string not configured")
        except Exception as e:
            logger.error(f"Lakebase connection error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def execute_query(self, query: str, params: Optional[tuple] = None) -> list[dict]:
        """
        Execute a SELECT query and return results as list of dicts
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()

    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """
        Execute an INSERT/UPDATE/DELETE query and return affected rows
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount

    def execute_many(self, query: str, params_list: list[tuple]) -> int:
        """
        Execute batch INSERT/UPDATE
        """
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.executemany(query, params_list)
                conn.commit()
                return cursor.rowcount


# Global instance
lakebase = LakebaseConnection()


# Convenience functions for common queries
def get_desk_risk_summary(desk: Optional[str] = None) -> list[dict]:
    """Get desk risk summary from app_read schema"""
    query = """
        SELECT desk, book, ccy,
               total_pnl_usd, total_delta_usd, total_vega_usd, total_cs01_usd,
               trade_count, last_updated
        FROM app_read.desk_risk_summary
    """

    if desk:
        query += " WHERE desk = %s"
        return lakebase.execute_query(query, (desk,))
    else:
        query += " ORDER BY total_pnl_usd DESC"
        return lakebase.execute_query(query)


def get_var_summary(desk: Optional[str] = None) -> list[dict]:
    """Get VaR summary from app_read schema"""
    query = """
        SELECT desk, var_99_1d, var_95_1d, expected_shortfall, calc_time
        FROM app_read.var_summary
    """

    if desk:
        query += " WHERE desk = %s"
        return lakebase.execute_query(query, (desk,))
    else:
        query += " ORDER BY var_99_1d DESC"
        return lakebase.execute_query(query)


def get_risk_limits() -> list[dict]:
    """Get risk limits"""
    query = """
        SELECT desk, metric, limit_value, ccy
        FROM trading.risk_limits
        ORDER BY desk, metric
    """
    return lakebase.execute_query(query)


def get_approval_requests(status: str = "PENDING") -> list[dict]:
    """Get approval requests"""
    query = """
        SELECT request_id, wf_type, title, payload, status,
               requested_by, created_at, resolved_at, resolved_by, comment
        FROM workflows.approval_requests
        WHERE status = %s
        ORDER BY created_at DESC
    """
    return lakebase.execute_query(query, (status,))


def update_approval_request(request_id: int, status: str, resolved_by: str, comment: Optional[str] = None):
    """Update approval request status"""
    query = """
        UPDATE workflows.approval_requests
        SET status = %s, resolved_at = now(), resolved_by = %s, comment = %s
        WHERE request_id = %s
    """
    return lakebase.execute_update(query, (status, resolved_by, comment, request_id))


def get_trades(desk: Optional[str] = None, limit: int = 100) -> list[dict]:
    """Get recent trades"""
    query = """
        SELECT trade_id, desk, book, instrument_type, instrument_name,
               ccy, notional, notional_usd, trade_date, status,
               created_at, updated_at
        FROM trading.trades
    """

    if desk:
        query += " WHERE desk = %s"
        query += f" ORDER BY created_at DESC LIMIT {limit}"
        return lakebase.execute_query(query, (desk,))
    else:
        query += f" ORDER BY created_at DESC LIMIT {limit}"
        return lakebase.execute_query(query)


def get_positions(desk: Optional[str] = None) -> list[dict]:
    """Get current positions"""
    query = """
        SELECT position_id, desk, book, instrument_name, ccy,
               quantity, market_value_usd, pnl_usd,
               delta_usd, vega_usd, cs01_usd, snapshot_time
        FROM trading.positions
    """

    if desk:
        query += " WHERE desk = %s"
        return lakebase.execute_query(query, (desk,))
    else:
        query += " ORDER BY pnl_usd DESC"
        return lakebase.execute_query(query)


def get_curves(ccy: Optional[str] = None) -> list[dict]:
    """Get interest rate curves"""
    query = """
        SELECT ccy, tenor, rate, as_of_time
        FROM pricing.curves
        WHERE as_of_time = (SELECT MAX(as_of_time) FROM pricing.curves)
    """

    if ccy:
        query += " AND ccy = %s"
        query += " ORDER BY CASE tenor WHEN '1M' THEN 1 WHEN '3M' THEN 2 WHEN '6M' THEN 3 WHEN '1Y' THEN 4 WHEN '2Y' THEN 5 WHEN '5Y' THEN 6 WHEN '10Y' THEN 7 WHEN '30Y' THEN 8 END"
        return lakebase.execute_query(query, (ccy,))
    else:
        query += " ORDER BY ccy, CASE tenor WHEN '1M' THEN 1 WHEN '3M' THEN 2 WHEN '6M' THEN 3 WHEN '1Y' THEN 4 WHEN '2Y' THEN 5 WHEN '5Y' THEN 6 WHEN '10Y' THEN 7 WHEN '30Y' THEN 8 END"
        return lakebase.execute_query(query)
