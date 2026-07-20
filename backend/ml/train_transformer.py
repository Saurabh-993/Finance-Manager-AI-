"""
train_transformer.py — Step 5: the Transformer challenger.

WHY: the LSTM reads 60 days one-by-one, and its training signal fades as it travels
back through those steps (vanishing gradient). A Transformer instead lets EVERY day
look directly at EVERY other day in one shot — "attention" — so nothing fades.

Our architecture (deliberately tiny, every layer explainable):

  Input (60 days × 1 feature)
    │
  Dense(32)            each day's single price becomes a 32-number description
    +                   ("embedding" — richer than one raw number)
  Position embedding    attention has NO sense of order, so we ADD a learned
    │                   "I am day #17" vector to each day
  MultiHeadAttention    every day scores every other day: "how much should I
    │  (2 heads)        look at you?" → weighted mix. 2 heads = 2 viewpoints.
  Add & LayerNorm       residual: keep the original + what attention found
    │                   (stabilizes training)
  Dense(64) → Dense(32) small feed-forward "thinking" layer per day
  Add & LayerNorm       another residual
    │
  Take LAST day vector  the most recent day's description — now enriched by
    │                   attention over all 60 days. (We first tried averaging all
    │                   60 days: it diluted recent info and val loss was ~4x worse.
    │                   Measured, not guessed.)
  Dense(1)              tomorrow's scaled price

Trained on EXACTLY the same windows, seeds, and yardstick as the LSTM — fair fight.

Run:  python ml\\train_transformer.py
"""
import sys, os, time
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

# Same silent-crash fix as train_lstm.py — must precede the tensorflow import.
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import numpy as np
import tensorflow as tf
from tensorflow import keras
from app.config import DATA_DIR, ROOT_DIR
from ml.model_utils import evaluate_and_record

tf.random.set_seed(42)
np.random.seed(42)

MODELS_DIR = ROOT_DIR / "outputs" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

D_MODEL = 32   # size of each day's description vector


def build_transformer(window_size: int) -> keras.Model:
    inputs = keras.layers.Input(shape=(window_size, 1))

    # 1. Embed: 1 number per day → 32 numbers per day
    x = keras.layers.Dense(D_MODEL)(inputs)

    # 2. Positional embedding: a learned vector for each position 0..59, added on.
    #    Without this, shuffling the 60 days wouldn't change the output — bad!
    positions = keras.ops.arange(0, window_size, 1)   # [0, 1, ..., 59] = day numbers
    pos_embedding = keras.layers.Embedding(input_dim=window_size, output_dim=D_MODEL)(positions)
    x = x + pos_embedding

    # 3. Self-attention: each day attends to all 60 days (including itself)
    attn = keras.layers.MultiHeadAttention(num_heads=2, key_dim=16)(x, x)
    x = keras.layers.LayerNormalization()(x + attn)          # residual + normalize

    # 4. Feed-forward block (applied to each day independently)
    ff = keras.layers.Dense(64, activation="relu")(x)
    ff = keras.layers.Dense(D_MODEL)(ff)
    x = keras.layers.LayerNormalization()(x + ff)            # residual + normalize

    # 5. Keep only the LAST day's vector — it has already "attended" to all 60 days,
    #    and the most recent day carries the strongest signal about tomorrow.
    x = x[:, -1, :]
    x = keras.layers.Dropout(0.2)(x)
    outputs = keras.layers.Dense(1)(x)

    model = keras.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="mse")   # identical to LSTM setup
    return model


def main():
    data = dict(np.load(DATA_DIR / "processed.npz", allow_pickle=True))
    X_train, y_train = data["X_train"], data["y_train"]
    print(f"Training on {X_train.shape[0]} windows of {X_train.shape[1]} days")

    model = build_transformer(X_train.shape[1])
    model.summary()

    early_stop = keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=5, restore_best_weights=True)

    start = time.time()
    history = model.fit(
        X_train, y_train,
        validation_split=0.1, epochs=50, batch_size=32,   # identical to LSTM
        callbacks=[early_stop], verbose=1,
    )
    train_seconds = time.time() - start

    model.save(MODELS_DIR / "transformer.keras")
    evaluate_and_record(model, "transformer", data, history, train_seconds)


if __name__ == "__main__":
    main()
