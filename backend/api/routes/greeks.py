"""
Greeks & Sensitivities API Routes
"""

from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from backend.db.lakebase import get_positions, get_desk_risk_summary
from backend.db.unity_catalog import get_gold_greeks_enriched

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/summary")
async def get_greeks_summary(desk: Optional[str] = None):
    """Get Greeks summary (PV01, CS01, Vega, Theta)"""
    try:
        summary = get_desk_risk_summary(desk=desk)

        greeks = {
            "pv01": sum(s.get("total_delta_usd", 0) for s in summary),
            "cs01": sum(s.get("total_cs01_usd", 0) for s in summary),
            "vega": sum(s.get("total_vega_usd", 0) for s in summary),
        }

        return greeks
    except Exception as e:
        logger.error(f"Error in get_greeks_summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/positions")
async def get_greeks_positions(desk: Optional[str] = None):
    """Get position-level Greeks"""
    try:
        positions = get_positions(desk=desk)
        enriched = get_gold_greeks_enriched(desk=desk, limit=500)

        return {
            "realtime": positions,
            "enriched": enriched
        }
    except Exception as e:
        logger.error(f"Error in get_greeks_positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ladder/{greek_type}")
async def get_greek_ladder(greek_type: str, desk: Optional[str] = None):
    """Get Greek ladder by tenor"""
    try:
        # Placeholder - would aggregate by tenor in production
        positions = get_gold_greeks_enriched(desk=desk)

        return {
            "greek_type": greek_type,
            "ladder": positions[:20]  # Sample data
        }
    except Exception as e:
        logger.error(f"Error in get_greek_ladder: {e}")
        raise HTTPException(status_code=500, detail=str(e))
