"""
fetch_data.py — Step 1: download ~5 years of daily data and store it.

Flow: yFinance → pandas DataFrame → (a) CSV backup in data/  (b) PostgreSQL 'prices' table.

WHY both CSV and DB?
- DB is what the API and models read (single source of truth, queryable with SQL).
- CSV is a cheap backup so you can rerun EDA/training offline without hitting Yahoo again.

Run:  python ml\\fetch_data.py
"""
import sys, json
from pathlib import Path

# Make 'app' importable when running this file directly from backend/
sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd
import yfinance as yf
from sqlalchemy import text
from app.config import TICKERS, HISTORY_PERIOD, DATA_DIR, METRICS_DIR
from app.database import engine, init_tables


def fetch_one(ticker: str) -> pd.DataFrame:
    """Download one ticker's history and return a clean DataFrame."""
    # .history() gives simple columns (Open, High, Low, Close, Volume) — easy to explain.
    # Prices are split/dividend-adjusted so old prices are comparable to today's.
    df = yf.Ticker(ticker).history(period=HISTORY_PERIOD)

    df = df.reset_index()                          # Date moves from index to a column
    df["Date"] = df["Date"].dt.tz_localize(None)   # drop timezone info (DB stores plain dates)
    df = df[["Date", "Open", "High", "Low", "Close", "Volume"]]
    df.columns = ["date", "open", "high", "low", "close", "volume"]  # match DB schema
    df.insert(0, "ticker", ticker)
    return df


def main():
    init_tables()
    all_stats = {}

    for ticker in TICKERS:
        df = fetch_one(ticker)

        # (a) CSV backup
        df.to_csv(DATA_DIR / f"{ticker}.csv", index=False)

        # (b) Database: delete old rows for this ticker, then insert fresh ones.
        # WHY delete-then-insert: rerunning the script never creates duplicates.
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM prices WHERE ticker = :t"), {"t": ticker})
        df.to_sql("prices", engine, if_exists="append", index=False)

        # Record REAL dataset stats (used in resume/EXPLAIN.md — never invented)
        all_stats[ticker] = {
            "rows": len(df),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }
        print(f"{ticker}: {len(df)} rows  ({all_stats[ticker]['start_date']} → {all_stats[ticker]['end_date']})")

    # Save measured dataset stats to a JSON file
    summary = {
        "tickers": TICKERS,
        "n_tickers": len(TICKERS),
        "total_rows": sum(s["rows"] for s in all_stats.values()),
        "per_ticker": all_stats,
    }
    with open(METRICS_DIR / "dataset_stats.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\nTOTAL: {summary['total_rows']} rows across {summary['n_tickers']} tickers")
    print(f"Stats saved to outputs/metrics/dataset_stats.json")


if __name__ == "__main__":
    main()
