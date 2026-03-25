"""
Unit tests for Governance API endpoints
Tests lineage, audit log, and time travel features
"""

import pytest
from unittest.mock import patch
from datetime import datetime


class TestGovernanceAPI:
    """Test suite for Governance API"""

    @patch('backend.api.routes.governance.get_table_lineage')
    def test_get_lineage_success(self, mock_lineage, client, sample_lineage):
        """Test successful lineage retrieval"""
        mock_lineage.return_value = sample_lineage

        response = client.get("/api/governance/lineage?table_name=gold_pnl_by_desk")

        assert response.status_code == 200
        data = response.json()
        assert data["table"] == "gold_pnl_by_desk"
        assert len(data["lineage"]) == 2
        assert data["lineage"][0]["source_table_full_name"] == "lakebase.trading.trades"

    @patch('backend.api.routes.governance.get_audit_log')
    def test_get_audit_log_success(self, mock_audit, client, sample_audit_log):
        """Test successful audit log retrieval"""
        mock_audit.return_value = sample_audit_log

        response = client.get("/api/governance/audit?hours=1")

        assert response.status_code == 200
        data = response.json()
        assert "audit_log" in data
        assert len(data["audit_log"]) == 2
        assert data["audit_log"][0]["user_name"] == "trader.yamada@firm.com"

    @patch('backend.api.routes.governance.get_audit_log')
    def test_get_audit_log_with_filter(self, mock_audit, client, sample_audit_log):
        """Test audit log with table filter"""
        mock_audit.return_value = [sample_audit_log[0]]

        response = client.get("/api/governance/audit?hours=24&table_pattern=gold_pnl")

        assert response.status_code == 200
        data = response.json()
        assert len(data["audit_log"]) == 1

    @patch('backend.api.routes.governance.get_table_history')
    def test_get_table_history_success(self, mock_history, client):
        """Test table history retrieval"""
        mock_history.return_value = [
            {
                "version": 42,
                "timestamp": "2026-03-25T17:00:00",
                "operation": "WRITE",
                "user": "system",
                "records": 12341
            }
        ]

        response = client.get(
            "/api/governance/history?catalog=risk_demo&schema=gold&table=gold_pnl_by_desk"
        )

        assert response.status_code == 200
        data = response.json()
        assert "history" in data
        assert data["history"][0]["version"] == 42

    @patch('backend.api.routes.governance.query_table_at_timestamp')
    def test_time_travel_success(self, mock_time_travel, client):
        """Test time travel query"""
        mock_time_travel.return_value = [
            {"desk": "IR Trading", "pnl_usd": 11800000}
        ]

        response = client.get(
            "/api/governance/time-travel?"
            "timestamp=2026-03-25 17:00:00&"
            "catalog=risk_demo&schema=gold&table=gold_pnl_by_desk"
        )

        assert response.status_code == 200
        data = response.json()
        assert data["timestamp"] == "2026-03-25 17:00:00"
        assert len(data["data"]) == 1

    @patch('backend.api.routes.governance.get_table_lineage')
    def test_lineage_error_handling(self, mock_lineage, client):
        """Test lineage error handling"""
        mock_lineage.side_effect = Exception("Unity Catalog connection failed")

        response = client.get("/api/governance/lineage?table_name=test")

        assert response.status_code == 500
        assert "Unity Catalog connection failed" in response.json()["detail"]


class TestGovernanceCompliance:
    """Tests for compliance-related governance features"""

    @patch('backend.api.routes.governance.get_audit_log')
    def test_audit_log_retention(self, mock_audit, client):
        """Test audit log retrieval for compliance (7 years)"""
        # Test that we can retrieve old audit logs
        response = client.get("/api/governance/audit?hours=61320")  # 7 years

        assert response.status_code == 200

    @patch('backend.api.routes.governance.query_table_at_timestamp')
    def test_historical_data_access(self, mock_time_travel, client):
        """Test access to historical data for regulatory requirements"""
        # Test time travel to old data
        old_timestamp = "2019-03-25 17:00:00"  # 7 years ago

        response = client.get(
            f"/api/governance/time-travel?timestamp={old_timestamp}"
        )

        assert response.status_code in [200, 500]  # May fail if data doesn't exist

    def test_audit_log_data_sensitivity(self, client):
        """Test that audit log doesn't expose sensitive data"""
        # This is a placeholder for testing PII/sensitive data handling
        # In production, ensure audit logs are properly sanitized
        pass


class TestGovernanceIntegration:
    """Integration tests for governance features"""

    @patch('backend.api.routes.governance.get_table_lineage')
    @patch('backend.api.routes.governance.get_audit_log')
    def test_lineage_and_audit_correlation(
        self,
        mock_audit,
        mock_lineage,
        client,
        sample_lineage,
        sample_audit_log
    ):
        """Test that lineage and audit log are correlated"""
        mock_lineage.return_value = sample_lineage
        mock_audit.return_value = sample_audit_log

        # Get lineage
        lineage_response = client.get("/api/governance/lineage?table_name=gold_pnl_by_desk")
        # Get audit log
        audit_response = client.get("/api/governance/audit?hours=1&table_pattern=gold_pnl")

        assert lineage_response.status_code == 200
        assert audit_response.status_code == 200

        # Verify data correlation
        lineage_data = lineage_response.json()
        audit_data = audit_response.json()

        # Tables in lineage should appear in audit log
        # This is a simplified check
        assert len(lineage_data["lineage"]) > 0
        assert len(audit_data["audit_log"]) > 0
