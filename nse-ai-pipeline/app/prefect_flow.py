import os
from prefect import flow, task, get_run_logger, serve
from db import insert_ohlc_bulk
from collectors.yfinance_collector import collect_symbols, df_to_ohlc_rows

# ==============================================
# TASK: Fetch + Store Data For Each Symbol
# ==============================================
@task
def process_symbol(symbol: str, df):
    logger = get_run_logger()

    if df is None or df.empty:
        logger.warning(f"⚠ No data returned for {symbol}")
        return 0

    # Convert to Timescale rows
    try:
        rows = df_to_ohlc_rows(df, symbol=symbol, exchange="NSE")
    except Exception as e:
        logger.error(f"❌ Error cleaning {symbol}: {e}")
        return 0

    if not rows:
        logger.warning(f"⚠ No clean rows to insert for {symbol}")
        return 0

    # Insert into TimescaleDB
    try:
        insert_ohlc_bulk(rows)
        logger.info(f"✅ Inserted {len(rows)} rows for {symbol}")
        return len(rows)
    except Exception as e:
        logger.error(f"❌ DB insert failed for {symbol}: {e}")
        return 0


# ==============================================
# FLOW: Collect + Store All NSE Symbols
# ==============================================
@flow(name="daily-nse-collector")
def daily_data_collector():
    logger = get_run_logger()
    logger.info("🚀 Starting NSE daily data collection...")

    data = collect_symbols()  # returns dict { symbol: df }

    total_rows = 0

    for symbol, df in data.items():
        inserted = process_symbol.submit(symbol, df).result()  # Using submit for parallel execution
        total_rows += inserted

    logger.info(f"✅ Finished: Total rows inserted = {total_rows}")
    return total_rows


# ==============================================
# Deployment for Prefect
# ==============================================
if __name__ == "__main__":
    serve(
        daily_data_collector.to_deployment(
            name="daily-nse-collector-deployment",
            work_pool_name="default-agent-pool",  # Ensure your agent pool exists
            schedule={
                "cron": "0 8 * * *",  # Every day at 8 AM IST
                "timezone": "Asia/Kolkata"
            },
            tags=["nse", "stock_data"]
        )
    )
