-- ============================================================================
-- Risk System Demo - Lakebase Schema Setup
-- Version: 0.5-demo
-- Purpose: Migration pitch demo - Databricks HTAP强み体験
-- ============================================================================

-- ============================================================================
-- 書き込み層 (Write Layer)
-- ============================================================================

-- Trading Schema
CREATE SCHEMA IF NOT EXISTS trading;
CREATE SCHEMA IF NOT EXISTS pricing;
CREATE SCHEMA IF NOT EXISTS workflows;

-- Trades Table
CREATE TABLE IF NOT EXISTS trading.trades (
    trade_id         VARCHAR(16) PRIMARY KEY,
    desk             VARCHAR(64) NOT NULL,
    book             VARCHAR(32) NOT NULL,
    instrument_type  VARCHAR(16),
    instrument_name  VARCHAR(64),
    ccy              CHAR(3),
    notional         NUMERIC(18,2),
    notional_usd     NUMERIC(18,2),
    trade_date       DATE,
    status           VARCHAR(16) DEFAULT 'CONFIRMED',
    source_system    VARCHAR(32) DEFAULT 'DEMO_SIM',
    created_at       TIMESTAMPTZ DEFAULT now(),
    updated_at       TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_trades_desk ON trading.trades(desk);
CREATE INDEX IF NOT EXISTS idx_trades_status ON trading.trades(status);
CREATE INDEX IF NOT EXISTS idx_trades_date ON trading.trades(trade_date);

-- Positions Table
CREATE TABLE IF NOT EXISTS trading.positions (
    position_id      VARCHAR(16) PRIMARY KEY,
    desk             VARCHAR(64),
    book             VARCHAR(32),
    instrument_name  VARCHAR(64),
    ccy              CHAR(3),
    quantity         NUMERIC(18,4),
    market_value_usd NUMERIC(18,2),
    pnl_usd          NUMERIC(18,2),
    delta_usd        NUMERIC(18,2),
    vega_usd         NUMERIC(18,2),
    cs01_usd         NUMERIC(18,2),
    snapshot_time    TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_positions_desk ON trading.positions(desk);
CREATE INDEX IF NOT EXISTS idx_positions_snapshot ON trading.positions(snapshot_time);

-- Pricing Curves Table
CREATE TABLE IF NOT EXISTS pricing.curves (
    id               SERIAL PRIMARY KEY,
    ccy              CHAR(3),
    tenor            VARCHAR(8),
    rate             NUMERIC(12,8),
    as_of_time       TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_curves_ccy ON pricing.curves(ccy);
CREATE INDEX IF NOT EXISTS idx_curves_asof ON pricing.curves(as_of_time);

-- Volatility Surfaces Table
CREATE TABLE IF NOT EXISTS pricing.vol_surfaces (
    id               SERIAL PRIMARY KEY,
    underlying       VARCHAR(32),
    tenor            VARCHAR(8),
    atm_vol          NUMERIC(10,6),
    as_of_time       TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_vol_underlying ON pricing.vol_surfaces(underlying);

-- Risk Limits Table
CREATE TABLE IF NOT EXISTS trading.risk_limits (
    desk             VARCHAR(64),
    metric           VARCHAR(32),
    limit_value      NUMERIC(18,2),
    ccy              CHAR(3) DEFAULT 'USD',
    PRIMARY KEY (desk, metric)
);

-- Approval Workflow Table [DEMO]
CREATE TABLE IF NOT EXISTS workflows.approval_requests (
    request_id       SERIAL PRIMARY KEY,
    wf_type          VARCHAR(32),
    title            TEXT,
    payload          JSONB,
    status           VARCHAR(16) DEFAULT 'PENDING',
    requested_by     VARCHAR(64),
    created_at       TIMESTAMPTZ DEFAULT now(),
    resolved_at      TIMESTAMPTZ,
    resolved_by      VARCHAR(64),
    comment          TEXT
);

CREATE INDEX IF NOT EXISTS idx_approval_status ON workflows.approval_requests(status);
CREATE INDEX IF NOT EXISTS idx_approval_created ON workflows.approval_requests(created_at);

-- ============================================================================
-- 読み取り層 (Read Layer - for App)
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS app_read;

-- Desk Risk Summary Table
CREATE TABLE IF NOT EXISTS app_read.desk_risk_summary (
    desk             VARCHAR(64),
    book             VARCHAR(32),
    ccy              CHAR(3),
    total_pnl_usd    NUMERIC(18,2),
    total_delta_usd  NUMERIC(18,2),
    total_vega_usd   NUMERIC(18,2),
    total_cs01_usd   NUMERIC(18,2),
    trade_count      INTEGER,
    last_updated     TIMESTAMPTZ,
    PRIMARY KEY (desk, book, ccy)
);

-- VaR Summary Table
CREATE TABLE IF NOT EXISTS app_read.var_summary (
    desk                VARCHAR(64) PRIMARY KEY,
    var_99_1d           NUMERIC(18,2),
    var_95_1d           NUMERIC(18,2),
    expected_shortfall  NUMERIC(18,2),
    calc_time           TIMESTAMPTZ
);

-- ============================================================================
-- 初期データ投入
-- ============================================================================

-- Risk Limits
INSERT INTO trading.risk_limits (desk, metric, limit_value, ccy) VALUES
    ('IR Trading', 'VaR_99',  35000000,  'USD'),
    ('IR Trading', 'PV01',   200000000,  'USD'),
    ('FX Options', 'VaR_99',  20000000,  'USD'),
    ('FX Options', 'Vega',    50000000,  'USD'),
    ('Credit',     'CS01',    15000000,  'USD'),
    ('Credit',     'VaR_99',  25000000,  'USD'),
    ('Equity',     'VaR_99',  30000000,  'USD'),
    ('Equity',     'Vega',    25000000,  'USD')
ON CONFLICT (desk, metric) DO NOTHING;

-- Sample Curves (JPY, USD, EUR)
INSERT INTO pricing.curves (ccy, tenor, rate) VALUES
    ('JPY', '1M',  0.00150000),
    ('JPY', '3M',  0.00180000),
    ('JPY', '6M',  0.00220000),
    ('JPY', '1Y',  0.00280000),
    ('JPY', '2Y',  0.00350000),
    ('JPY', '5Y',  0.00480000),
    ('JPY', '10Y', 0.00650000),
    ('JPY', '30Y', 0.00820000),
    ('USD', '1M',  0.05250000),
    ('USD', '3M',  0.05280000),
    ('USD', '6M',  0.05320000),
    ('USD', '1Y',  0.05100000),
    ('USD', '2Y',  0.04850000),
    ('USD', '5Y',  0.04500000),
    ('USD', '10Y', 0.04300000),
    ('USD', '30Y', 0.04450000),
    ('EUR', '1M',  0.03800000),
    ('EUR', '3M',  0.03850000),
    ('EUR', '6M',  0.03900000),
    ('EUR', '1Y',  0.03700000),
    ('EUR', '2Y',  0.03500000),
    ('EUR', '5Y',  0.03200000),
    ('EUR', '10Y', 0.03100000),
    ('EUR', '30Y', 0.03250000);

-- Sample Vol Surfaces
INSERT INTO pricing.vol_surfaces (underlying, tenor, atm_vol) VALUES
    ('USDJPY', '1M',  0.085000),
    ('USDJPY', '3M',  0.090000),
    ('USDJPY', '6M',  0.095000),
    ('USDJPY', '1Y',  0.105000),
    ('EURUSD', '1M',  0.070000),
    ('EURUSD', '3M',  0.075000),
    ('EURUSD', '6M',  0.080000),
    ('EURUSD', '1Y',  0.090000);

-- ============================================================================
-- 完了メッセージ
-- ============================================================================
DO $$
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Lakebase Schema Setup Complete!';
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Schemas created: trading, pricing, workflows, app_read';
    RAISE NOTICE 'Next step: Configure Lakehouse Sync CDC';
    RAISE NOTICE '========================================';
END $$;
