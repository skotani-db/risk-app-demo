"""
Home API Routes
Provides KPI summary, approval requests, and scenario triggers
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

from backend.db.lakebase import (
    get_desk_risk_summary,
    get_var_summary,
    get_risk_limits,
    get_approval_requests
)

logger = logging.getLogger(__name__)
router = APIRouter()


class DeskSummary(BaseModel):
    desk: str
    total_pnl_usd: float
    var_utilization_pct: float
    status: str  # "normal", "warning", "alert"


class ApprovalRequest(BaseModel):
    request_id: int
    wf_type: str
    title: str
    requested_by: str
    created_at: datetime


class HomeSummaryResponse(BaseModel):
    total_pnl: float
    max_var_utilization: float
    max_var_desk: str
    approval_count: int
    active_positions: int
    last_updated: datetime
    desks: List[DeskSummary]
    approval_requests: List[ApprovalRequest]


@router.get("/summary", response_model=HomeSummaryResponse)
async def get_home_summary():
    """
    Get home page summary - KPIs, desk summaries, and approval requests
    """
    try:
        # Get desk risk summaries
        desk_summaries = get_desk_risk_summary()
        var_summaries = get_var_summary()
        risk_limits = get_risk_limits()
        approvals = get_approval_requests(status="PENDING")

        # Calculate totals
        total_pnl = sum(d.get("total_pnl_usd", 0) for d in desk_summaries)
        active_positions = sum(d.get("trade_count", 0) for d in desk_summaries)

        # Calculate VaR utilization
        limits_dict = {(l["desk"], l["metric"]): l["limit_value"] for l in risk_limits}

        max_var_utilization = 0
        max_var_desk = ""

        desk_data = []
        for summary in desk_summaries:
            desk = summary["desk"]
            pnl = summary.get("total_pnl_usd", 0)

            # Find corresponding VaR
            var_data = next((v for v in var_summaries if v["desk"] == desk), None)
            if var_data:
                var_99 = var_data.get("var_99_1d", 0)
                limit_key = (desk, "VaR_99")
                limit = limits_dict.get(limit_key, 1)  # Avoid division by zero

                utilization = (var_99 / limit * 100) if limit > 0 else 0

                if utilization > max_var_utilization:
                    max_var_utilization = utilization
                    max_var_desk = desk

                # Determine status
                status = "normal"
                if utilization >= 90:
                    status = "alert"
                elif utilization >= 80:
                    status = "warning"

                desk_data.append(DeskSummary(
                    desk=desk,
                    total_pnl_usd=float(pnl),
                    var_utilization_pct=float(utilization),
                    status=status
                ))

        # Format approval requests
        approval_list = [
            ApprovalRequest(
                request_id=a["request_id"],
                wf_type=a["wf_type"],
                title=a["title"],
                requested_by=a["requested_by"],
                created_at=a["created_at"]
            )
            for a in approvals[:10]  # Limit to 10
        ]

        return HomeSummaryResponse(
            total_pnl=float(total_pnl),
            max_var_utilization=float(max_var_utilization),
            max_var_desk=max_var_desk,
            approval_count=len(approvals),
            active_positions=active_positions,
            last_updated=datetime.now(),
            desks=desk_data,
            approval_requests=approval_list
        )

    except Exception as e:
        logger.error(f"Error in get_home_summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/desk/{desk_name}")
async def get_desk_detail(desk_name: str):
    """
    Get detailed information for a specific desk
    """
    try:
        summaries = get_desk_risk_summary(desk=desk_name)
        var_data = get_var_summary(desk=desk_name)

        if not summaries:
            raise HTTPException(status_code=404, detail=f"Desk {desk_name} not found")

        return {
            "desk": desk_name,
            "risk_summary": summaries,
            "var": var_data
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_desk_detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class ScenarioTriggerRequest(BaseModel):
    scenario_type: str  # "large_trade", "curve_shock", "limit_approach", "eod"
    parameters: Dict[str, Any]


@router.post("/trigger-scenario")
async def trigger_scenario(request: ScenarioTriggerRequest):
    """
    Trigger demo scenario
    This would integrate with the simulator in production
    """
    try:
        # Placeholder - would call simulator functions
        return {
            "status": "triggered",
            "scenario_type": request.scenario_type,
            "parameters": request.parameters,
            "message": f"Scenario {request.scenario_type} triggered successfully"
        }

    except Exception as e:
        logger.error(f"Error in trigger_scenario: {e}")
        raise HTTPException(status_code=500, detail=str(e))
