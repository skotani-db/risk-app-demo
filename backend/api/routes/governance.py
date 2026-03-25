"""Governance API Routes - Unity Catalog Lineage, Audit, Time Travel"""
from fastapi import APIRouter, HTTPException
from typing import Optional
import logging
from backend.db.unity_catalog import (
    get_table_lineage,
    get_audit_log,
    get_table_history,
    query_table_at_timestamp
)

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/lineage")
async def get_lineage(table_name: str = "gold_pnl_by_desk"):
    """Get data lineage for a table"""
    try:
        lineage = get_table_lineage(table_name)
        return {"table": table_name, "lineage": lineage}
    except Exception as e:
        logger.error(f"Error in get_lineage: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/audit")
async def get_audit(hours: int = 1, table_pattern: Optional[str] = None):
    """Get audit log"""
    try:
        audit = get_audit_log(hours=hours, table_pattern=table_pattern)
        return {"audit_log": audit}
    except Exception as e:
        logger.error(f"Error in get_audit: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_history(catalog: str = "risk_demo", schema: str = "gold", table: str = "gold_pnl_by_desk"):
    """Get table history"""
    try:
        history = get_table_history(catalog, schema, table)
        return {"history": history}
    except Exception as e:
        logger.error(f"Error in get_history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/time-travel")
async def time_travel(
    timestamp: str,
    catalog: str = "risk_demo",
    schema: str = "gold",
    table: str = "gold_pnl_by_desk",
    limit: int = 100
):
    """Query table at specific timestamp"""
    try:
        data = query_table_at_timestamp(catalog, schema, table, timestamp, limit)
        return {"timestamp": timestamp, "data": data}
    except Exception as e:
        logger.error(f"Error in time_travel: {e}")
        raise HTTPException(status_code=500, detail=str(e))
