"""Real-time Risk Monitor API Routes"""
from fastapi import APIRouter, HTTPException
from typing import Optional
import logging
from backend.db.lakebase import get_desk_risk_summary, get_var_summary

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/realtime")
async def get_realtime_monitor(desk: Optional[str] = None):
    """Get real-time risk monitoring data"""
    try:
        risk = get_desk_risk_summary(desk=desk)
        var = get_var_summary(desk=desk)
        return {"risk": risk, "var": var, "alerts": []}
    except Exception as e:
        logger.error(f"Error in get_realtime_monitor: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_alerts():
    """Get current risk alerts"""
    return {"alerts": [
        {"time": "14:15", "severity": "warning", "desk": "FX Options", "message": "VaR 91% utilization"},
        {"time": "13:40", "severity": "info", "desk": "All", "message": "EOD position received"}
    ]}
