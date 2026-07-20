"""
train_lstm.py — Step 4: the LSTM baseline.

The whole model is 3 Lego blocks:
    LSTM(64)  → reads the 60 days in order, keeping a running memory
    Dropout   → randomly ignores 20% of neurons while training (fights overfitting)
    Dense(1)  → squashes the memory into one number: tomorrow's scaled price

Everything measurable is MEASURED: epochs, losses, RMSE/MAE/MAPE, wall-clock time.

Run:  python ml\\train_lstm.py
"""
import sys, os, time
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

# MUST be set before importing tensorflow: oneDNN's CPU fast-path crashed silently
# on this machine (real debugging war story — TF is C++ under the hood, and native
# crashes produce no Python traceback). This disables it; results are identical.
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import numpy as np
import tensorflow as tf
from tensorflow import keras
from app.config import DATA_DIR, ROOT_DIR
from ml.model_utils import evaluate_and_record

tf.random.set_seed(42)   # same result every run → reproducible resume numbers
np.random.seed(42)

MODELS_DIR = ROOT_DIR / "outputs" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def build_lstm(window_size: int) -> keras.Model:
    model = keras.Sequential([
        keras.layers.Input(shape=(window_size, 1)),  # 60 timesteps, 1 feature (close)
        keras.layers.LSTM(64),                       # 64 memory units; returns final state only
        keras.layers.Dropout(0.2),
        keras.layers.Dense(1),                       # one output = next day's scaled price
    ])
    # Adam = standard adaptive optimizer; MSE = mean squared error (big misses hurt more)
    model.compile(optimizer="adam", loss="mse")
    return model


def main():
    data = dict(np.load(DATA_DIR / "processed.npz", allow_pickle=True))
    X_train, y_train = data["X_train"], data["y_train"]
    print(f"Training on {X_train.shape[0]} windows of {X_train.shape[1]} days")

    model = build_lstm(X_train.shape[1])
    model.summary()

    # EarlyStopping: watch validation loss; if it stops improving for 5 epochs,
    # stop and roll back to the best weights. Prevents overfitting AND saves time.
    early_stop = keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=5, restore_best_weights=True)

    start = time.time()
    history = model.fit(
        X_train, y_train,
        validation_split=0.1,   # last 10% of train windows used to watch overfitting
        epochs=50,              # upper limit; EarlyStopping usually ends sooner
        batch_size=32,          # weights update after every 32 examples
        callbacks=[early_stop],
        verbose=1,
    )
    train_seconds = time.time() - start   # REAL measured training time

    model.save(MODELS_DIR / "lstm.keras")
    evaluate_and_record(model, "lstm", data, history, train_seconds)


if __name__ == "__main__":
    main()
