import psycopg2
from psycopg2.extras import execute_values
import os

DB_USER = os.getenv("TIMESCALE_USER", "ts_user")
DB_PASS = os.getenv("TIMESCALE_PASSWORD", "ts_pass")
DB_NAME = os.getenv("TIMESCALE_DB", "stock_data")
DB_HOST = os.getenv("TIMESCALE_HOST", "timescaledb")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=5432
    )

def insert_ohlc_bulk(rows):
    """
    rows = [
      (timestamp, symbol, exchange, open, high, low, close, volume)
    ]
    """
    query = """
    INSERT INTO ohlc_ticks (time, symbol, exchange, open, high, low, close, volume)
    VALUES %s
    ON CONFLICT (time, symbol) DO NOTHING;
    """

    try:
        conn = get_connection()
        cur = conn.cursor()

        execute_values(cur, query, rows)

        conn.commit()
        cur.close()
        conn.close()
        print(f"✅ Inserted {len(rows)} rows into TimescaleDB")

    except Exception as e:
        print("❌ Timescale insert error:", e)
