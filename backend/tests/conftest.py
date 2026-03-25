"""
Pytest configuration and fixtures for backend tests
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, MagicMock
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from backend.main import app


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def mock_lakebase():
    """Mock Lakebase connection"""
    mock = Mock()
    mock.execute_query.return_value = []
    mock.execute_update.return_value = 1
    return mock


@pytest.fixture
def mock_unity_catalog():
    """Mock Unity Catalog connection"""
    mock = Mock()
    mock.execute_query.return_value = []
    return mock


@pytest.fixture
def sample_desk_summary():
    """Sample desk risk summary data"""
    return [
        {
            "desk": "IR Trading",
            "book": "IR-A",
            "ccy": "USD",
            "total_pnl_usd": 12300000,
            "total_delta_usd": 8100000,
            "total_vega_usd": 3200000,
            "total_cs01_usd": 1000000,
            "trade_count": 245,
            "last_updated": "2026-03-25T14:30:00"
        },
        {
            "desk": "FX Options",
            "book": "FX-G10",
            "ccy": "USD",
            "total_pnl_usd": 8100000,
            "total_delta_usd": 5400000,
            "total_vega_usd": 2100000,
            "total_cs01_usd": 600000,
            "trade_count": 182,
            "last_updated": "2026-03-25T14:30:00"
        }
    ]


@pytest.fixture
def sample_var_summary():
    """Sample VaR summary data"""
    return [
        {
            "desk": "IR Trading",
            "var_99_1d": 28400000,
            "var_95_1d": 21200000,
            "expected_shortfall": 35000000,
            "calc_time": "2026-03-25T14:30:00"
        },
        {
            "desk": "FX Options",
            "var_99_1d": 18200000,
            "var_95_1d": 14100000,
            "expected_shortfall": 22000000,
            "calc_time": "2026-03-25T14:30:00"
        }
    ]


@pytest.fixture
def sample_risk_limits():
    """Sample risk limits data"""
    return [
        {"desk": "IR Trading", "metric": "VaR_99", "limit_value": 35000000, "ccy": "USD"},
        {"desk": "IR Trading", "metric": "PV01", "limit_value": 200000000, "ccy": "USD"},
        {"desk": "FX Options", "metric": "VaR_99", "limit_value": 20000000, "ccy": "USD"},
        {"desk": "FX Options", "metric": "Vega", "limit_value": 50000000, "ccy": "USD"},
    ]


@pytest.fixture
def sample_approval_requests():
    """Sample approval request data"""
    return [
        {
            "request_id": 1,
            "wf_type": "LIMIT_CHANGE",
            "title": "FX Options VaR ¥20M→¥25M",
            "payload": {},
            "status": "PENDING",
            "requested_by": "trader.tanaka@firm.com",
            "created_at": "2026-03-25T10:30:00"
        },
        {
            "request_id": 2,
            "wf_type": "MODEL_PROMO",
            "title": "ir_curve_jpy v3 本番昇格申請",
            "payload": {},
            "status": "PENDING",
            "requested_by": "trader.sato@firm.com",
            "created_at": "2026-03-25T09:15:00"
        }
    ]


@pytest.fixture
def sample_trades():
    """Sample trades data"""
    return [
        {
            "trade_id": "TR-00421",
            "desk": "IR Trading",
            "book": "IR-A",
            "instrument_type": "IRS",
            "instrument_name": "JPY IRS 5Y",
            "ccy": "JPY",
            "notional": 1000000000,
            "notional_usd": 6700000,
            "trade_date": "2026-03-25",
            "status": "CONFIRMED",
            "created_at": "2026-03-25T14:25:30"
        }
    ]


@pytest.fixture
def sample_lineage():
    """Sample data lineage"""
    return [
        {
            "source_table_full_name": "lakebase.trading.trades",
            "target_table_full_name": "risk_demo.bronze.trades",
            "created_by": "system",
            "created_at": "2026-03-25T00:00:00"
        },
        {
            "source_table_full_name": "risk_demo.bronze.trades",
            "target_table_full_name": "risk_demo.silver.silver_trades",
            "created_by": "system",
            "created_at": "2026-03-25T00:05:00"
        }
    ]


@pytest.fixture
def sample_audit_log():
    """Sample audit log"""
    return [
        {
            "user_name": "trader.yamada@firm.com",
            "action_name": "SELECT",
            "request_params": "table=gold_pnl_by_desk",
            "event_time": "2026-03-25T14:31:02"
        },
        {
            "user_name": "riskmanager@firm.com",
            "action_name": "SELECT",
            "request_params": "table=gold_greeks_enriched",
            "event_time": "2026-03-25T14:28:44"
        }
    ]
