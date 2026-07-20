"""
eda.py — Step 2: Exploratory Data Analysis. Reads prices from the DB,
saves 4 portfolio-ready charts to outputs/plots/.

Charts:
1. price_trends.png        — 5y growth of all tickers, normalized to 100
2. rolling_volatility.png  — 30-day rolling volatility (risk over time)
3. correlation_heatmap.png — how the stocks' daily returns move together
4. moving_averages.png     — AAPL close vs 50/200-day moving averages

Run:  python ml\\eda.py
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd
import matplotlib
matplotlib.use("Agg")            # save files without needing a display window
import matplotlib.pyplot as plt
import seaborn as sns
from app.config import TICKERS, TARGET_TICKER, PLOTS_DIR
from app.database import engine

sns.set_theme(style="whitegrid")           # clean look for portfolio screenshots
DPI = 150                                   # crisp images


def load_close_prices() -> pd.DataFrame:
    """One column per ticker, indexed by date. Built with a single SQL query."""
    df = pd.read_sql("SELECT ticker, date, close FROM prices ORDER BY date", engine)
    df["date"] = pd.to_datetime(df["date"])
    # pivot: rows=dates, columns=tickers, values=close  (wide format for plotting)
    return df.pivot(index="date", columns="ticker", values="close")


def plot_price_trends(prices: pd.DataFrame):
    # Normalize every stock to start at 100 — otherwise NVDA's scale hides the others.
    normalized = prices / prices.iloc[0] * 100
    ax = normalized.plot(figsize=(12, 6), linewidth=1.8)
    ax.set_title("5-Year Growth (normalized to 100 at start)", fontsize=14, weight="bold")
    ax.set_ylabel("Growth index"); ax.set_xlabel("")
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "price_trends.png", dpi=DPI); plt.close()


def plot_rolling_volatility(prices: pd.DataFrame):
    # Daily return = % change day-to-day. Volatility = std-dev of returns over a
    # 30-day window — a simple, standard measure of "how risky is this stock lately".
    returns = prices.pct_change()
    vol = returns.rolling(window=30).std() * 100    # in %
    ax = vol.plot(figsize=(12, 6), linewidth=1.5)
    ax.set_title("30-Day Rolling Volatility (std-dev of daily returns, %)", fontsize=14, weight="bold")
    ax.set_ylabel("Volatility %"); ax.set_xlabel("")
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "rolling_volatility.png", dpi=DPI); plt.close()


def plot_correlation_heatmap(prices: pd.DataFrame):
    # Correlate DAILY RETURNS, not raw prices — raw prices all trend up over 5 years,
    # which fakes high correlation. Returns show true co-movement.
    corr = prices.pct_change().corr()
    plt.figure(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="crest", vmin=0, vmax=1, square=True)
    plt.title("Correlation of Daily Returns", fontsize=14, weight="bold")
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "correlation_heatmap.png", dpi=DPI); plt.close()


def plot_moving_averages(prices: pd.DataFrame):
    # Classic trader view: 50-day MA (short trend) vs 200-day MA (long trend).
    close = prices[TARGET_TICKER]
    plt.figure(figsize=(12, 6))
    plt.plot(close, label="Close", linewidth=1.2)
    plt.plot(close.rolling(50).mean(), label="50-day MA", linewidth=1.8)
    plt.plot(close.rolling(200).mean(), label="200-day MA", linewidth=1.8)
    plt.title(f"{TARGET_TICKER} — Close vs Moving Averages", fontsize=14, weight="bold")
    plt.ylabel("Price (USD)"); plt.legend()
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "moving_averages.png", dpi=DPI); plt.close()


def main():
    prices = load_close_prices()
    print(f"Loaded {prices.shape[0]} dates × {prices.shape[1]} tickers from DB")
    plot_price_trends(prices)
    plot_rolling_volatility(prices)
    plot_correlation_heatmap(prices)
    plot_moving_averages(prices)
    print(f"4 charts saved to {PLOTS_DIR}")


if __name__ == "__main__":
    main()
