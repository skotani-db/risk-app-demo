"""
PnL Explain API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
import logging

from backend.db.lakebase import get_desk_risk_summary, get_trades, get_positions
from backend.db.unity_catalog import get_gold_pnl_by_desk

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/summary")
async def get_pnl_summary(desk: Optional[str] = None, date_filter: Optional[str] = None):
    """Get PnL summary and attribution"""
    try:
        # Get from both Lakebase (real-time) and Gold layer (enriched)
        lakebase_data = get_desk_risk_summary(desk=desk)
        gold_data = get_gold_pnl_by_desk(desk=desk)

        return {
            "realtime": lakebase_data,
            "historical": gold_data
        }
    except Exception as e:
        logger.error(f"Error in get_pnl_summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades")
async def get_pnl_trades(desk: Optional[str] = None, limit: int = 100):
    """Get trade-level PnL details"""
    try:
        trades = get_trades(desk=desk, limit=limit)
        positions = get_positions(desk=desk)

        return {
            "trades": trades,
            "positions": positions
        }
    except Exception as e:
        logger.error(f"Error in get_pnl_trades: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/attribution")
async def get_pnl_attribution(desk: str):
    """Get PnL attribution (Delta, Vega, Theta, etc.)"""
    try:
        summary = get_desk_risk_summary(desk=desk)

        if not summary:
            raise HTTPException(status_code=404, detail=f"Desk {desk} not found")

        # Calculate attribution percentages
        total_pnl = sum(s.get("total_pnl_usd", 0) for s in summary)

        attribution = {
            "total_pnl": total_pnl,
            "delta_pnl": sum(s.get("total_delta_usd", 0) for s in summary),
            "vega_pnl": sum(s.get("total_vega_usd", 0) for s in summary),
            "cs01_pnl": sum(s.get("total_cs01_usd", 0) for s in summary),
        }

        return attribution
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_pnl_attribution: {e}")
        raise HTTPException(status_code=500, detail=str(e))
