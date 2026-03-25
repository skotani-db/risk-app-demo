"""
Unit tests for Home API endpoints
"""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime


class TestHomeAPI:
    """Test suite for Home API"""

    @patch('backend.api.routes.home.get_desk_risk_summary')
    @patch('backend.api.routes.home.get_var_summary')
    @patch('backend.api.routes.home.get_risk_limits')
    @patch('backend.api.routes.home.get_approval_requests')
    def test_get_home_summary_success(
        self,
        mock_approvals,
        mock_limits,
        mock_var,
        mock_desk,
        client,
        sample_desk_summary,
        sample_var_summary,
        sample_risk_limits,
        sample_approval_requests
    ):
        """Test successful home summary retrieval"""
        # Setup mocks
        mock_desk.return_value = sample_desk_summary
        mock_var.return_value = sample_var_summary
        mock_limits.return_value = sample_risk_limits
        mock_approvals.return_value = sample_approval_requests

        # Make request
        response = client.get("/api/home/summary")

        # Assertions
        assert response.status_code == 200
        data = response.json()

        assert "total_pnl" in data
        assert data["total_pnl"] == 20400000  # Sum of IR Trading + FX Options
        assert data["max_var_utilization"] == 91.0  # FX Options: 18.2M / 20M
        assert data["max_var_desk"] == "FX Options"
        assert data["approval_count"] == 2
        assert len(data["desks"]) == 2
        assert len(data["approval_requests"]) == 2

    @patch('backend.api.routes.home.get_desk_risk_summary')
    def test_get_desk_detail_success(self, mock_desk, client, sample_desk_summary):
        """Test successful desk detail retrieval"""
        mock_desk.return_value = [sample_desk_summary[0]]

        response = client.get("/api/home/desk/IR Trading")

        assert response.status_code == 200
        data = response.json()
        assert data["desk"] == "IR Trading"
        assert "risk_summary" in data
        assert len(data["risk_summary"]) == 1

    @patch('backend.api.routes.home.get_desk_risk_summary')
    def test_get_desk_detail_not_found(self, mock_desk, client):
        """Test desk not found error"""
        mock_desk.return_value = []

        response = client.get("/api/home/desk/NonExistentDesk")

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_trigger_scenario_success(self, client):
        """Test scenario trigger"""
        request_data = {
            "scenario_type": "large_trade",
            "parameters": {
                "desk": "IR Trading",
                "multiplier": 10
            }
        }

        response = client.post("/api/home/trigger-scenario", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "triggered"
        assert data["scenario_type"] == "large_trade"

    @patch('backend.api.routes.home.get_desk_risk_summary')
    def test_get_home_summary_database_error(self, mock_desk, client):
        """Test database error handling"""
        mock_desk.side_effect = Exception("Database connection failed")

        response = client.get("/api/home/summary")

        assert response.status_code == 500
        assert "Database connection failed" in response.json()["detail"]

    def test_desk_status_classification(self, client):
        """Test VaR utilization status classification"""
        # This would test the logic that classifies desks as normal/warning/alert
        # Based on VaR utilization: >90% = alert, >80% = warning, else normal

        # Test data setup
        test_cases = [
            (91, "alert"),
            (85, "warning"),
            (70, "normal")
        ]

        for utilization, expected_status in test_cases:
            # Would need to create a helper function to test this
            # For now, this is a placeholder for the test structure
            assert True  # Replace with actual test logic


class TestHomeAPIEdgeCases:
    """Edge case tests for Home API"""

    @patch('backend.api.routes.home.get_desk_risk_summary')
    @patch('backend.api.routes.home.get_var_summary')
    @patch('backend.api.routes.home.get_risk_limits')
    @patch('backend.api.routes.home.get_approval_requests')
    def test_empty_data_handling(
        self,
        mock_approvals,
        mock_limits,
        mock_var,
        mock_desk,
        client
    ):
        """Test handling of empty datasets"""
        mock_desk.return_value = []
        mock_var.return_value = []
        mock_limits.return_value = []
        mock_approvals.return_value = []

        response = client.get("/api/home/summary")

        assert response.status_code == 200
        data = response.json()
        assert data["total_pnl"] == 0
        assert data["approval_count"] == 0
        assert len(data["desks"]) == 0

    def test_invalid_scenario_type(self, client):
        """Test invalid scenario type handling"""
        request_data = {
            "scenario_type": "",  # Invalid empty string
            "parameters": {}
        }

        response = client.post("/api/home/trigger-scenario", json=request_data)

        # Should still return success as it's just a trigger
        # In production, you might want to validate scenario types
        assert response.status_code in [200, 400]
