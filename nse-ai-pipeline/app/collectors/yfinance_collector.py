# yfinance_collector.py
import yfinance as yf
import pandas as pd
from datetime import timezone

def collect_symbols():
    """
    Fetches NSE symbols and returns a dict:
    { symbol: df }
    """
    symbols = [
        "RELIANCE.NS",
        "TCS.NS",
        "INFY.NS",
        "HDFCBANK.NS",
        "ICICIBANK.NS",
        "LT.NS",
        "KOTAKBANK.NS",
        "SBIN.NS",
        "HINDUNILVR.NS",
    ]

    data = {}
    for sym in symbols:
        try:
            df = yf.download(sym, period="5d", interval="1d", progress=False)
            data[sym] = df
        except Exception:
            data[sym] = pd.DataFrame()

    return data

def df_to_ohlc_rows(df: pd.DataFrame, symbol: str, exchange="NSE"):

    def _scalar(x, default=0):
        import pandas as pd
        if isinstance(x, pd.Series):
            if len(x) > 0:
                return x.iloc[0]
            return default
        return x if x is not None else default

    if df is None or df.empty:
        return []

    df = df.copy()
    df.reset_index(inplace=True)

    # Standardize datetime column
    if "Date" in df.columns:
        df.rename(columns={"Date": "time"}, inplace=True)
    elif "Datetime" in df.columns:
        df.rename(columns={"Datetime": "time"}, inplace=True)
    else:
        df.rename(columns={df.columns[0]: "time"}, inplace=True)

    rows = []
    for _, row in df.iterrows():
        try:
            tval = row["time"]

            # Fix Series timestamp
            if isinstance(tval, pd.Series):
                tval = tval.iloc[0]

            ts = pd.to_datetime(tval, errors="coerce")
            if pd.isna(ts):
                print("skip row: invalid timestamp")
                continue

            if ts.tzinfo is None:
                ts = ts.tz_localize("UTC")
            else:
                ts = ts.tz_convert("UTC")

            rows.append((
                ts,
                symbol,
                exchange,
                float(_scalar(row.get("Open", 0))),
                float(_scalar(row.get("High", 0))),
                float(_scalar(row.get("Low", 0))),
                float(_scalar(row.get("Close", 0))),
                int(_scalar(row.get("Volume", 0))),
            ))

        except Exception as e:
            print("skip row:", e)
            continue

    return rows
