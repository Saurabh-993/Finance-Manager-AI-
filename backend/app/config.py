"""
config.py — one place for every setting.

WHY: if tickers, paths, or the DB URL are hard-coded in five scripts, changing
one thing means editing five files. Every other file imports from here.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root = two levels up from this file (backend/app/config.py -> FinanceManager_AI/)
ROOT_DIR = Path(__file__).resolve().parents[2]

# Load backend/.env into environment variables (DATABASE_URL, GROQ_API_KEY)
load_dotenv(ROOT_DIR / "backend" / ".env")

# --- Database ---
# Falls back to a local SQLite file if .env is missing, so scripts still run.
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{ROOT_DIR / 'data' / 'finance_ai.db'}")

# --- Data settings ---
TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA"]
HISTORY_PERIOD = "5y"          # ~5 years of daily candles per ticker

# --- Folders (created automatically if missing) ---
DATA_DIR = ROOT_DIR / "data"
PLOTS_DIR = ROOT_DIR / "outputs" / "plots"
METRICS_DIR = ROOT_DIR / "outputs" / "metrics"
for d in (DATA_DIR, PLOTS_DIR, METRICS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# --- ML settings (Phase 2+) ---
TARGET_TICKER = "AAPL"         # the ticker both models forecast (fair comparison: same data)
WINDOW_SIZE = 60               # model sees 60 past days to predict day 61
TRAIN_SPLIT = 0.8              # first 80% of time = train, last 20% = test (never shuffle time series!)
