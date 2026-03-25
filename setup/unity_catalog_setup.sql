-- ============================================================================
-- Unity Catalog Setup for Risk Demo
-- Creates catalog, schemas, and configures governance features
-- ============================================================================

-- Create catalog
CREATE CATALOG IF NOT EXISTS risk_demo;
USE CATALOG risk_demo;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Raw data from Lakebase via Lakehouse Sync';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Validated and enriched data';
CREATE SCHEMA IF NOT EXISTS gold COMMENT 'Business-level aggregated data';
CREATE SCHEMA IF NOT EXISTS governance COMMENT 'Governance tables (user mappings, etc.)';

-- ============================================================================
-- Lakehouse Sync Configuration (CDC from Lakebase to Delta)
-- ============================================================================

-- Note: These commands should be run in Lakebase first, then synced to Delta
-- The actual sync is configured via Lakebase ALTER TABLE commands

-- Bronze tables (synced from Lakebase)
-- These will be created automatically by Lakehouse Sync

-- Example sync setup (run in Lakebase):
/*
ALTER TABLE trading.trades
  ENABLE LAKEHOUSE SYNC
  TARGET CATALOG risk_demo
  TARGET SCHEMA bronze
  TARGET TABLE trades
  MODE CDC;

ALTER TABLE trading.positions
  ENABLE LAKEHOUSE SYNC
  TARGET CATALOG risk_demo
  TARGET SCHEMA bronze
  TARGET TABLE positions
  MODE CDC;

ALTER TABLE pricing.curves
  ENABLE LAKEHOUSE SYNC
  TARGET CATALOG risk_demo
  TARGET SCHEMA bronze
  TARGET TABLE curves
  MODE CDC;

ALTER TABLE trading.risk_limits
  ENABLE LAKEHOUSE SYNC
  TARGET CATALOG risk_demo
  TARGET SCHEMA bronze
  TARGET TABLE risk_limits
  MODE CDC;
*/

-- ============================================================================
-- Governance Setup - User Desk Mapping for Row Filters
-- ============================================================================

USE SCHEMA governance;

CREATE TABLE IF NOT EXISTS user_desk_mapping (
    databricks_user STRING,
    desk STRING,
    is_risk_manager BOOLEAN DEFAULT false
) COMMENT 'User to desk mapping for row-level security';

-- Insert sample users
INSERT INTO user_desk_mapping VALUES
    ('trader.yamada@firm.com',   'IR Trading',  false),
    ('trader.tanaka@firm.com',   'FX Options',  false),
    ('trader.sato@firm.com',     'Credit',      false),
    ('trader.suzuki@firm.com',   'Equity',      false),
    ('riskmanager@firm.com',      NULL,          true);

-- ============================================================================
-- Row Filter Function
-- ============================================================================

CREATE OR REPLACE FUNCTION governance.desk_row_filter(desk STRING)
RETURNS BOOLEAN
LANGUAGE SQL
COMMENT 'Row filter: traders see own desk only, risk managers see all'
RETURN (
    SELECT CASE
        WHEN is_risk_manager THEN true
        WHEN m.desk = desk   THEN true
        ELSE false
    END
    FROM risk_demo.governance.user_desk_mapping m
    WHERE m.databricks_user = current_user()
    LIMIT 1
);

-- Note: Row filters will be applied to gold tables after they are created by Lakeflow

-- ============================================================================
-- Gold Table Placeholders (created by Lakeflow, filters applied after)
-- ============================================================================

USE SCHEMA gold;

-- These tables will be created by the Lakeflow pipeline
-- After creation, apply row filters:

/*
ALTER TABLE risk_demo.gold.gold_pnl_by_desk
SET ROW FILTER risk_demo.governance.desk_row_filter ON (desk);

ALTER TABLE risk_demo.gold.gold_greeks_enriched
SET ROW FILTER risk_demo.governance.desk_row_filter ON (desk);

ALTER TABLE risk_demo.gold.gold_var_summary
SET ROW FILTER risk_demo.governance.desk_row_filter ON (desk);
*/

-- ============================================================================
-- Grant Permissions
-- ============================================================================

-- Grant usage on catalog to all users
GRANT USAGE ON CATALOG risk_demo TO `account users`;

-- Grant usage and select on schemas
GRANT USAGE, SELECT ON SCHEMA risk_demo.bronze TO `account users`;
GRANT USAGE, SELECT ON SCHEMA risk_demo.silver TO `account users`;
GRANT USAGE, SELECT ON SCHEMA risk_demo.gold TO `account users`;
GRANT USAGE, SELECT ON SCHEMA risk_demo.governance TO `account users`;

-- ============================================================================
-- Completion Message
-- ============================================================================

SELECT '========================================' AS message
UNION ALL SELECT 'Unity Catalog Setup Complete!'
UNION ALL SELECT '========================================'
UNION ALL SELECT 'Catalog: risk_demo'
UNION ALL SELECT 'Schemas: bronze, silver, gold, governance'
UNION ALL SELECT ''
UNION ALL SELECT 'Next steps:'
UNION ALL SELECT '1. Configure Lakehouse Sync in Lakebase'
UNION ALL SELECT '2. Deploy Lakeflow pipeline'
UNION ALL SELECT '3. Apply row filters to gold tables'
UNION ALL SELECT '========================================';
