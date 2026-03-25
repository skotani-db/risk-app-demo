"""Pipeline Monitoring API Routes"""
from fastapi import APIRouter, HTTPException
import logging
from backend.db.unity_catalog import get_dlt_expectations, get_pipeline_status

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/status")
async def get_pipeline_status_endpoint():
    """Get pipeline status"""
    try:
        return {"pipelines": get_pipeline_status()}
    except Exception as e:
        logger.error(f"Error in get_pipeline_status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/quality")
async def get_data_quality():
    """Get data quality metrics"""
    try:
        expectations = get_dlt_expectations()
        return {"expectations": expectations}
    except Exception as e:
        logger.error(f"Error in get_data_quality: {e}")
        raise HTTPException(status_code=500, detail=str(e))
