-- Create extensions
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- OHLC ticks hypertable
CREATE TABLE IF NOT EXISTS ohlc_ticks (
  time TIMESTAMPTZ NOT NULL,
  symbol TEXT NOT NULL,
  exchange TEXT,
  open DOUBLE PRECISION,
  high DOUBLE PRECISION,
  low DOUBLE PRECISION,
  close DOUBLE PRECISION,
  volume BIGINT,
  PRIMARY KEY (time, symbol)
);

SELECT create_hypertable('ohlc_ticks', 'time', if_not_exists => TRUE);

CREATE INDEX IF NOT EXISTS idx_ohlc_symbol_time ON ohlc_ticks (symbol, time DESC);

-- Features hypertable
CREATE TABLE IF NOT EXISTS features (
  time TIMESTAMPTZ NOT NULL,
  symbol TEXT NOT NULL,
  features JSONB,
  PRIMARY KEY (time, symbol)
);

SELECT create_hypertable('features', 'time', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_features_symbol_time ON features (symbol, time DESC);

-- Model predictions
CREATE TABLE IF NOT EXISTS model_preds (
  time TIMESTAMPTZ NOT NULL,
  symbol TEXT NOT NULL,
  model_name TEXT,
  pred_prob DOUBLE PRECISION,
  horizon TEXT,
  metadata JSONB,
  PRIMARY KEY (time, model_name, symbol)
);

SELECT create_hypertable('model_preds', 'time', if_not_exists => TRUE);
