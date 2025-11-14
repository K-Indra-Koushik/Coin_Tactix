-- Bitcoin Investment Agent Database Schema
-- This schema uses TimescaleDB for time-series optimization

-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Create Bitcoin OHLCV data table
CREATE TABLE IF NOT EXISTS btc_ohlcv (
    timestamp TIMESTAMPTZ NOT NULL,
    open DECIMAL(20, 8) NOT NULL,
    high DECIMAL(20, 8) NOT NULL,
    low DECIMAL(20, 8) NOT NULL,
    close DECIMAL(20, 8) NOT NULL,
    volume DECIMAL(20, 2) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create hypertable for btc_ohlcv (TimescaleDB optimization)
SELECT create_hypertable('btc_ohlcv', 'timestamp', if_not_exists => TRUE);

-- Create Bitcoin on-chain metrics table
CREATE TABLE IF NOT EXISTS btc_onchain_metrics (
    time TIMESTAMPTZ NOT NULL,
    mvrv_ratio DECIMAL(10, 4),
    puell_multiple DECIMAL(10, 4),
    sopr DECIMAL(10, 4),
    nvt_ratio DECIMAL(10, 4),
    realized_price DECIMAL(20, 8),
    market_cap DECIMAL(20, 2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create hypertable for btc_onchain_metrics
SELECT create_hypertable('btc_onchain_metrics', 'time', if_not_exists => TRUE);

-- Create macroeconomic indicators table
CREATE TABLE IF NOT EXISTS macro_indicators (
    time TIMESTAMPTZ NOT NULL,
    indicator_name VARCHAR(50) NOT NULL,
    value DECIMAL(15, 4) NOT NULL,
    source VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create hypertable for macro_indicators
SELECT create_hypertable('macro_indicators', 'time', if_not_exists => TRUE);

-- Create technical indicators table
CREATE TABLE IF NOT EXISTS technical_indicators (
    timestamp TIMESTAMPTZ NOT NULL,
    sma_50 DECIMAL(20, 8),
    sma_200 DECIMAL(20, 8),
    rsi_14 DECIMAL(5, 2),
    macd DECIMAL(20, 8),
    macd_signal DECIMAL(20, 8),
    macd_histogram DECIMAL(20, 8),
    bb_upper DECIMAL(20, 8),
    bb_middle DECIMAL(20, 8),
    bb_lower DECIMAL(20, 8),
    bb_width DECIMAL(10, 4),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create hypertable for technical_indicators
SELECT create_hypertable('technical_indicators', 'timestamp', if_not_exists => TRUE);

-- Create predictions table
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    prediction_date TIMESTAMPTZ NOT NULL,
    predicted_price DECIMAL(20, 8) NOT NULL,
    confidence_score DECIMAL(5, 4),
    model_version VARCHAR(50),
    features_used JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create hypertable for predictions
SELECT create_hypertable('predictions', 'timestamp', if_not_exists => TRUE);

-- Create investment strategies table
CREATE TABLE IF NOT EXISTS investment_strategies (
    id SERIAL PRIMARY KEY,
    strategy_name VARCHAR(100) NOT NULL,
    investment_amount DECIMAL(20, 2) NOT NULL,
    time_horizon_days INTEGER NOT NULL,
    predicted_profit DECIMAL(20, 2),
    risk_score DECIMAL(5, 4),
    rationale TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_btc_ohlcv_timestamp ON btc_ohlcv (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_btc_onchain_time ON btc_onchain_metrics (time DESC);
CREATE INDEX IF NOT EXISTS idx_macro_time ON macro_indicators (time DESC);
CREATE INDEX IF NOT EXISTS idx_technical_timestamp ON technical_indicators (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_timestamp ON predictions (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_predictions_prediction_date ON predictions (prediction_date);

-- Create composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_macro_indicator_time ON macro_indicators (indicator_name, time DESC);

-- Add constraints
ALTER TABLE btc_ohlcv ADD CONSTRAINT chk_positive_prices CHECK (open > 0 AND high > 0 AND low > 0 AND close > 0);
ALTER TABLE btc_ohlcv ADD CONSTRAINT chk_high_low CHECK (high >= low);
ALTER TABLE btc_onchain_metrics ADD CONSTRAINT chk_positive_metrics CHECK (mvrv_ratio > 0 AND puell_multiple > 0 AND sopr > 0);
ALTER TABLE macro_indicators ADD CONSTRAINT chk_positive_value CHECK (value > 0);

-- Create a view for recent market data
CREATE OR REPLACE VIEW recent_market_data AS
SELECT 
    o.timestamp,
    o.open,
    o.high,
    o.low,
    o.close,
    o.volume,
    t.sma_50,
    t.sma_200,
    t.rsi_14,
    t.macd,
    t.bb_upper,
    t.bb_lower
FROM btc_ohlcv o
LEFT JOIN technical_indicators t ON o.timestamp = t.timestamp
WHERE o.timestamp >= NOW() - INTERVAL '30 days'
ORDER BY o.timestamp DESC;

-- Create a view for investment analysis
CREATE OR REPLACE VIEW investment_analysis AS
SELECT 
    p.timestamp,
    p.prediction_date,
    p.predicted_price,
    p.confidence_score,
    o.close as current_price,
    (p.predicted_price - o.close) as price_change,
    ((p.predicted_price - o.close) / o.close * 100) as price_change_percent,
    p.features_used
FROM predictions p
JOIN btc_ohlcv o ON p.timestamp = o.timestamp
WHERE p.timestamp >= NOW() - INTERVAL '7 days'
ORDER BY p.timestamp DESC;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO bitcoin_analyzer_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO bitcoin_analyzer_user;
