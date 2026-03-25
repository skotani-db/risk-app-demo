"""
Integration tests for API endpoints
Tests full request/response cycle with mocked database
"""

import pytest
from unittest.mock import patch, MagicMock
import json


class TestAPIIntegration:
    """Integration tests for complete API workflows"""

    @patch('backend.db.lakebase.lakebase')
    @patch('backend.db.unity_catalog.unity_catalog')
    def test_home_to_governance_workflow(
        self,
        mock_uc,
        mock_lb,
        client,
        sample_desk_summary,
        sample_lineage
    ):
        """
        Test complete workflow: Home → Desk Detail → Governance
        Simulates user clicking from home page to governance
        """
        # Setup mocks
        mock_lb.execute_query.return_value = sample_desk_summary
        mock_uc.execute_query.return_value = sample_lineage

        # Step 1: Get home summary
        home_response = client.get("/api/home/summary")
        assert home_response.status_code == 200
        home_data = home_response.json()

        # Step 2: Get desk detail from home summary
        desk_name = home_data["desks"][0]["desk"] if home_data.get("desks") else "IR Trading"
        desk_response = client.get(f"/api/home/desk/{desk_name}")
        assert desk_response.status_code in [200, 404]  # May not exist in mock

        # Step 3: Check governance lineage
        lineage_response = client.get("/api/governance/lineage?table_name=gold_pnl_by_desk")
        assert lineage_response.status_code == 200
        lineage_data = lineage_response.json()
        assert "lineage" in lineage_data

    @patch('backend.db.lakebase.lakebase')
    def test_approval_workflow(self, mock_lb, client, sample_approval_requests):
        """Test approval request workflow"""
        # Setup mock
        mock_lb.execute_query.return_value = sample_approval_requests
        mock_lb.execute_update.return_value = 1

        # Step 1: Get pending approvals
        approvals_response = client.get("/api/limits/approvals?status=PENDING")
        assert approvals_response.status_code == 200
        approvals = approvals_response.json()
        assert len(approvals) == 2

        # Step 2: Approve a request
        approval_action = {
            "request_id": 1,
            "action": "approve",
            "resolved_by": "riskmanager@firm.com",
            "comment": "Approved based on Q2 volatility analysis"
        }
        approve_response = client.post("/api/limits/approve", json=approval_action)
        assert approve_response.status_code == 200
        assert approve_response.json()["status"] == "success"

    @patch('backend.db.lakebase.lakebase')
    @patch('backend.db.unity_catalog.unity_catalog')
    def test_real_time_monitoring_workflow(
        self,
        mock_uc,
        mock_lb,
        client,
        sample_desk_summary,
        sample_var_summary
    ):
        """Test real-time monitoring data flow"""
        # Setup mocks
        mock_lb.execute_query.side_effect = [
            sample_desk_summary,  # First call
            sample_var_summary     # Second call
        ]

        # Step 1: Get real-time monitor data
        monitor_response = client.get("/api/monitor/realtime")
        assert monitor_response.status_code == 200
        monitor_data = monitor_response.json()
        assert "risk" in monitor_data
        assert "var" in monitor_data

        # Step 2: Get alerts
        alerts_response = client.get("/api/monitor/alerts")
        assert alerts_response.status_code == 200

    def test_scenario_analysis_workflow(self, client):
        """Test scenario analysis workflow"""
        # Step 1: Run scenario
        scenario = {
            "ir_shock_bps": 50,
            "fx_shock_pct": 0.0,
            "equity_vol_shock_pct": 0.0,
            "credit_spread_shock_bps": 0
        }
        scenario_response = client.post("/api/scenario/run", json=scenario)
        assert scenario_response.status_code == 200
        result = scenario_response.json()
        assert "pnl_impact" in result
        assert "total_impact" in result


class TestAPIErrorHandling:
    """Integration tests for error handling"""

    @patch('backend.db.lakebase.lakebase')
    def test_database_connection_failure(self, mock_lb, client):
        """Test graceful handling of database connection failure"""
        mock_lb.execute_query.side_effect = Exception("Connection timeout")

        response = client.get("/api/home/summary")

        assert response.status_code == 500
        assert "Connection timeout" in response.json()["detail"]

    @patch('backend.db.unity_catalog.unity_catalog')
    def test_unity_catalog_unavailable(self, mock_uc, client):
        """Test handling when Unity Catalog is unavailable"""
        mock_uc.execute_query.side_effect = Exception("UC unavailable")

        response = client.get("/api/governance/lineage?table_name=test")

        assert response.status_code == 500

    def test_invalid_request_parameters(self, client):
        """Test validation of request parameters"""
        # Invalid scenario request
        invalid_scenario = {
            "ir_shock_bps": "invalid",  # Should be int
            "fx_shock_pct": "invalid"    # Should be float
        }

        response = client.post("/api/scenario/run", json=invalid_scenario)

        # Should return 422 Unprocessable Entity for validation errors
        assert response.status_code in [422, 500]


class TestAPIConcurrency:
    """Tests for concurrent API requests"""

    @patch('backend.db.lakebase.lakebase')
    def test_concurrent_read_requests(self, mock_lb, client, sample_desk_summary):
        """Test multiple concurrent read requests"""
        import concurrent.futures

        mock_lb.execute_query.return_value = sample_desk_summary

        def make_request():
            return client.get("/api/home/summary")

        # Make 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        # All should succeed
        assert all(r.status_code == 200 for r in results)

    @patch('backend.db.lakebase.lakebase')
    def test_concurrent_write_requests(self, mock_lb, client):
        """Test concurrent approval requests"""
        import concurrent.futures

        mock_lb.execute_update.return_value = 1

        def make_approval(request_id):
            return client.post("/api/limits/approve", json={
                "request_id": request_id,
                "action": "approve",
                "resolved_by": "test_user"
            })

        # Make concurrent approval requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_approval, i) for i in range(1, 6)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]

        # All should succeed
        assert all(r.status_code == 200 for r in results)


class TestAPIPerformance:
    """Performance tests for API endpoints"""

    @patch('backend.db.lakebase.lakebase')
    def test_response_time(self, mock_lb, client, sample_desk_summary):
        """Test API response time is within acceptable limits"""
        import time

        mock_lb.execute_query.return_value = sample_desk_summary

        start = time.time()
        response = client.get("/api/home/summary")
        end = time.time()

        assert response.status_code == 200
        assert (end - start) < 1.0  # Should respond within 1 second

    @patch('backend.db.lakebase.lakebase')
    def test_large_dataset_handling(self, mock_lb, client):
        """Test handling of large datasets"""
        # Create large dataset (1000 records)
        large_dataset = [
            {
                "desk": f"Desk_{i}",
                "book": f"Book_{i}",
                "ccy": "USD",
                "total_pnl_usd": i * 1000000,
                "total_delta_usd": i * 500000,
                "total_vega_usd": i * 200000,
                "total_cs01_usd": i * 100000,
                "trade_count": i * 10,
                "last_updated": "2026-03-25T14:30:00"
            }
            for i in range(1000)
        ]

        mock_lb.execute_query.return_value = large_dataset

        response = client.get("/api/home/summary")

        assert response.status_code == 200
        # Should handle large dataset without issues
        data = response.json()
        assert data["total_pnl"] > 0
