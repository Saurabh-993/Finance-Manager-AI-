"""
model_utils.py — shared evaluation/recording code so LSTM and Transformer are
judged by EXACTLY the same yardstick (fair comparison, no duplicated code).

evaluate_and_record() does, for any trained model:
 1. predict on the test set, un-scale back to dollars
 2. compute RMSE / MAE / MAPE (real, measured)
 3. save metrics  → outputs/metrics/<model>_metrics.json + model_metrics DB table
 4. save predictions → forecasts DB table (drives the React chart)
 5. save actual-vs-predicted plot → outputs/plots/
"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import text
from app.config import TARGET_TICKER, METRICS_DIR, PLOTS_DIR
from app.database import engine


def evaluate_and_record(model, model_name: str, data: dict, history, train_seconds: float):
    X_test, y_test = data["X_test"], data["y_test"]
    tmin, tmax = float(data["tmin"]), float(data["tmax"])
    test_dates = data["test_dates"]

    # 1. Predict (scaled 0..1) then inverse-scale to real dollars
    pred_scaled = model.predict(X_test, verbose=0).flatten()
    predicted = pred_scaled * (tmax - tmin) + tmin
    actual = y_test * (tmax - tmin) + tmin

    # 2. Metrics — plain formulas, no library magic
    errors = actual - predicted
    rmse = float(np.sqrt(np.mean(errors ** 2)))      # penalizes big misses extra
    mae = float(np.mean(np.abs(errors)))             # average $ error
    mape = float(np.mean(np.abs(errors / actual)) * 100)  # average % error

    # Training history — real values from Keras
    epochs_ran = len(history.history["loss"])
    final_train_loss = float(history.history["loss"][-1])
    final_val_loss = float(history.history["val_loss"][-1])

    metrics = {
        "model": model_name, "ticker": TARGET_TICKER,
        "test_samples": int(len(y_test)),
        "epochs": epochs_ran,
        "train_loss": round(final_train_loss, 6),
        "val_loss": round(final_val_loss, 6),
        "rmse": round(rmse, 4), "mae": round(mae, 4), "mape": round(mape, 4),
        "train_seconds": round(train_seconds, 2),
    }

    # 3. Save metrics: JSON file + DB row
    with open(METRICS_DIR / f"{model_name}_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    with engine.begin() as conn:
        conn.execute(text(
            "INSERT INTO model_metrics (model, ticker, epochs, train_loss, val_loss, rmse, mae, mape, train_seconds) "
            "VALUES (:model, :ticker, :epochs, :train_loss, :val_loss, :rmse, :mae, :mape, :train_seconds)"),
            {k: metrics[k] for k in ("model", "ticker", "epochs", "train_loss", "val_loss", "rmse", "mae", "mape", "train_seconds")})

    # 4. Save test-set predictions to 'forecasts' (delete old rows first = idempotent)
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM forecasts WHERE model = :m AND ticker = :t"),
                     {"m": model_name, "t": TARGET_TICKER})
    pd.DataFrame({
        "ticker": TARGET_TICKER, "date": test_dates, "model": model_name,
        "actual": actual, "predicted": predicted,
    }).to_sql("forecasts", engine, if_exists="append", index=False)

    # 5. Actual-vs-predicted plot
    plt.figure(figsize=(12, 6))
    plt.plot(pd.to_datetime(test_dates), actual, label="Actual", linewidth=1.6)
    plt.plot(pd.to_datetime(test_dates), predicted, label="Predicted", linewidth=1.6, alpha=0.85)
    plt.title(f"{TARGET_TICKER} — Actual vs Predicted ({model_name.upper()}, test set)",
              fontsize=14, weight="bold")
    plt.ylabel("Price (USD)"); plt.legend(); plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(PLOTS_DIR / f"{model_name}_actual_vs_predicted.png", dpi=150)
    plt.close()

    print(json.dumps(metrics, indent=2))
    print(f"Saved: metrics JSON, DB rows, and plot for {model_name}.")
    return metrics
