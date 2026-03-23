"""
Train a small binary text classifier (high vs low priority) from CSV and save Keras model.
CSV columns: task_description, priority (high|low).
"""
from __future__ import annotations

import argparse
import os
import sys

import pandas as pd
import tensorflow as tf
from tensorflow import keras

from app.priority_model import TaskPriorityClassifier


def main() -> int:
    parser = argparse.ArgumentParser(description="Train task priority classifier from CSV.")
    parser.add_argument(
        "--csv",
        default=os.environ.get("TRAINING_DATA_PATH", "data/tasks.csv"),
        help="Path to CSV with task_description,priority",
    )
    parser.add_argument(
        "--model-dir",
        default=os.environ.get("MODEL_DIR", "models/task_priority"),
        help="Directory to write SavedModel",
    )
    parser.add_argument("--epochs", type=int, default=80)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--max-features", type=int, default=256)
    parser.add_argument("--sequence-length", type=int, default=32)
    args = parser.parse_args()

    if not os.path.isfile(args.csv):
        print(f"CSV not found: {args.csv}", file=sys.stderr)
        return 1

    df = pd.read_csv(args.csv)
    if "task_description" not in df.columns or "priority" not in df.columns:
        print("CSV must have columns: task_description, priority", file=sys.stderr)
        return 1

    texts = df["task_description"].astype(str).tolist()
    pri = df["priority"].astype(str).str.lower().strip()
    if not pri.isin(["high", "low"]).all():
        print("priority must be only 'high' or 'low'", file=sys.stderr)
        return 1
    labels = (pri == "high").astype("float32").values

    model = TaskPriorityClassifier(
        max_features=args.max_features,
        sequence_length=args.sequence_length,
    )
    model.vectorize.adapt(texts)

    n = len(texts)
    val_split = 0.2 if n >= 5 else 0.0

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=1e-3),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(
        texts,
        labels,
        epochs=args.epochs,
        batch_size=min(args.batch_size, max(1, n)),
        validation_split=val_split,
        verbose=1,
    )

    model.save(args.model_dir)
    print(f"Saved model to {args.model_dir}")
    return 0


if __name__ == "__main__":
    tf.keras.utils.set_random_seed(42)
    raise SystemExit(main())
