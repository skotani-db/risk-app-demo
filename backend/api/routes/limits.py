"""Risk Limits & Approval Workflow API Routes"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
from backend.db.lakebase import get_risk_limits, get_var_summary, get_approval_requests, update_approval_request

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/status")
async def get_limits_status():
    """Get risk limits and current utilization"""
    try:
        limits = get_risk_limits()
        var = get_var_summary()
        utilization = []
        for limit in limits:
            var_data = next((v for v in var if v["desk"] == limit["desk"]), None)
            util = 0
            if var_data and limit["metric"] == "VaR_99":
                util = (var_data.get("var_99_1d", 0) / limit["limit_value"] * 100) if limit["limit_value"] > 0 else 0
            utilization.append({**limit, "current_value": var_data.get("var_99_1d", 0) if var_data else 0, "utilization_pct": util})
        return utilization
    except Exception as e:
        logger.error(f"Error in get_limits_status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/approvals")
async def get_approvals(status: str = "PENDING"):
    """Get approval requests"""
    try:
        return get_approval_requests(status=status)
    except Exception as e:
        logger.error(f"Error in get_approvals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class ApprovalAction(BaseModel):
    request_id: int
    action: str  # "approve" or "reject"
    resolved_by: str
    comment: Optional[str] = None

@router.post("/approve")
async def approve_request(action: ApprovalAction):
    """Approve or reject a request"""
    try:
        status = "APPROVED" if action.action == "approve" else "REJECTED"
        update_approval_request(action.request_id, status, action.resolved_by, action.comment)
        return {"status": "success", "request_id": action.request_id, "action": action.action}
    except Exception as e:
        logger.error(f"Error in approve_request: {e}")
        raise HTTPException(status_code=500, detail=str(e))
