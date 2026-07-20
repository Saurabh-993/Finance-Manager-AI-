"""
preprocess.py — Step 3: turn raw prices into model-ready arrays.

Two ideas, both simple:
1. MinMax scaling  — squeeze prices into 0..1 (neural nets train badly on big numbers).
2. Sliding windows — [60 past days] -> predict day 61. Each window = one training example.

CRITICAL (interview gold): we split BEFORE we scale.
The scaler learns min/max from TRAINING data only. If it saw the test data,
knowledge of "future" prices would leak into training = data leakage = fake results.

Output: data/processed.npz  (arrays + scaling constants + test dates)
Run:   python ml\\preprocess.py
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from app.config import TARGET_TICKER, WINDOW_SIZE, TRAIN_SPLIT, DATA_DIR
from app.database import engine


def make_windows(series: np.ndarray, window: int):
    """Slice a 1-D series into (X, y) pairs: X = window past values, y = next value."""
    X, y = [], []
    for i in range(window, len(series)):
        X.append(series[i - window : i])   # e.g. days 0..59
        y.append(series[i])                # day 60
    X = np.array(X).reshape(-1, window, 1) # (samples, 60 timesteps, 1 feature) — Keras format
    return X, np.array(y)


def main():
    # 1. Load the target ticker's closes, oldest first
    df = pd.read_sql(
        "SELECT date, close FROM prices WHERE ticker = %(t)s ORDER BY date"
        if engine.dialect.name != "sqlite" else
        "SELECT date, close FROM prices WHERE ticker = :t ORDER BY date",
        engine, params={"t": TARGET_TICKER},
    )
    closes = df["close"].to_numpy()
    dates = pd.to_datetime(df["date"])
    print(f"{TARGET_TICKER}: {len(closes)} days ({dates.min().date()} → {dates.max().date()})")

    # 2. Chronological split — first 80% train, last 20% test. NEVER shuffle time series.
    split = int(len(closes) * TRAIN_SPLIT)
    train_raw, test_raw = closes[:split], closes[split:]

    # 3. MinMax scale using TRAIN min/max only (manual = fully explainable)
    #    scaled = (x - min) / (max - min)   → inverse: x = scaled * (max - min) + min
    tmin, tmax = train_raw.min(), train_raw.max()
    train_scaled = (train_raw - tmin) / (tmax - tmin)
    test_scaled = (test_raw - tmin) / (tmax - tmin)   # same constants! test may exceed 0..1 — that's fine

    # 4. Windows. For the test set, prepend the last 60 train days so the very first
    #    test day also has 60 days of history behind it.
    X_train, y_train = make_windows(train_scaled, WINDOW_SIZE)
    test_with_context = np.concatenate([train_scaled[-WINDOW_SIZE:], test_scaled])
    X_test, y_test = make_windows(test_with_context, WINDOW_SIZE)
    test_dates = dates[split:].dt.strftime("%Y-%m-%d").to_numpy()  # aligns 1:1 with y_test

    # 5. Save everything the training scripts need
    out = DATA_DIR / "processed.npz"
    np.savez(out, X_train=X_train, y_train=y_train, X_test=X_test, y_test=y_test,
             tmin=tmin, tmax=tmax, test_dates=test_dates)
    print(f"X_train {X_train.shape}  X_test {X_test.shape}  → saved to {out}")


if __name__ == "__main__":
    main()
