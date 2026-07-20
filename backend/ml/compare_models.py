"""
compare_models.py — Step 6: the REAL comparison. No claims, only measurements.

Reads both models' measured metrics + test-set predictions, then produces:
1. outputs/metrics/comparison.json          — % improvements, computed from real numbers
2. outputs/plots/model_comparison_bars.png  — RMSE / MAE / MAPE side by side
3. outputs/plots/model_comparison_overlay.png — actual vs LSTM vs Transformer, one chart

Run:  python ml\\compare_models.py   (after both train scripts)
"""
import sys, json
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from app.config import TARGET_TICKER, METRICS_DIR, PLOTS_DIR
from app.database import engine


def pct_improvement(baseline: float, challenger: float) -> float:
    """How much lower (better) is the challenger? Positive = challenger wins."""
    return round((baseline - challenger) / baseline * 100, 2)


def main():
    # 1. Load the measured metrics JSONs written by the training scripts
    lstm = json.loads((METRICS_DIR / "lstm_metrics.json").read_text())
    trans = json.loads((METRICS_DIR / "transformer_metrics.json").read_text())

    comparison = {
        "ticker": TARGET_TICKER,
        "test_samples": lstm["test_samples"],
        "lstm": lstm,
        "transformer": trans,
        "improvement_pct": {   # positive = Transformer better
            "rmse": pct_improvement(lstm["rmse"], trans["rmse"]),
            "mae": pct_improvement(lstm["mae"], trans["mae"]),
            "mape": pct_improvement(lstm["mape"], trans["mape"]),
        },
    }
    (METRICS_DIR / "comparison.json").write_text(json.dumps(comparison, indent=2))

    print("=== MEASURED COMPARISON (test set, real numbers) ===")
    print(f"{'metric':8}{'LSTM':>10}{'Transformer':>14}{'improvement':>14}")
    for m in ("rmse", "mae", "mape"):
        print(f"{m.upper():8}{lstm[m]:>10}{trans[m]:>14}{comparison['improvement_pct'][m]:>13}%")
    print(f"train_s {lstm['train_seconds']:>10}{trans['train_seconds']:>14}")

    # 2. Bar chart: the three error metrics side by side
    metrics = ["rmse", "mae", "mape"]
    x = np.arange(len(metrics)); width = 0.35
    fig, ax = plt.subplots(figsize=(9, 6))
    b1 = ax.bar(x - width/2, [lstm[m] for m in metrics], width, label="LSTM")
    b2 = ax.bar(x + width/2, [trans[m] for m in metrics], width, label="Transformer")
    ax.bar_label(b1, fmt="%.2f"); ax.bar_label(b2, fmt="%.2f")
    ax.set_xticks(x); ax.set_xticklabels(["RMSE ($)", "MAE ($)", "MAPE (%)"])
    ax.set_title(f"{TARGET_TICKER} — LSTM vs Transformer (lower is better)",
                 fontsize=14, weight="bold")
    ax.legend(); ax.grid(axis="y", alpha=0.3)
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "model_comparison_bars.png", dpi=150); plt.close()

    # 3. Overlay chart: actual price vs both models' predictions
    df = pd.read_sql(
        "SELECT date, model, actual, predicted FROM forecasts "
        "WHERE ticker = %(t)s ORDER BY date"
        if engine.dialect.name != "sqlite" else
        "SELECT date, model, actual, predicted FROM forecasts "
        "WHERE ticker = :t ORDER BY date",
        engine, params={"t": TARGET_TICKER})
    df["date"] = pd.to_datetime(df["date"])
    lstm_df = df[df.model == "lstm"]; trans_df = df[df.model == "transformer"]

    plt.figure(figsize=(12, 6))
    plt.plot(lstm_df.date, lstm_df.actual, label="Actual", linewidth=2, color="black")
    plt.plot(lstm_df.date, lstm_df.predicted, label="LSTM", linewidth=1.4, alpha=0.85)
    plt.plot(trans_df.date, trans_df.predicted, label="Transformer", linewidth=1.4, alpha=0.85)
    plt.title(f"{TARGET_TICKER} — Actual vs Both Models (test set)", fontsize=14, weight="bold")
    plt.ylabel("Price (USD)"); plt.legend(); plt.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(PLOTS_DIR / "model_comparison_overlay.png", dpi=150); plt.close()

    print(f"\nSaved comparison.json + 2 charts to outputs/")


if __name__ == "__main__":
    main()
