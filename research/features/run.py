"""Reproduce F001 without importing the production application."""
import argparse
import json

import numpy as np
import pandas as pd

from .sources import energy, weather

SPLIT = pd.Timestamp("2026-01-01", tz="UTC")


def calendar(index):
    local = index.tz_convert("Europe/Stockholm")
    return local.hour, local.dayofweek >= 5, local.month


def design(frame):
    hour, weekend, month = calendar(frame.index)
    temp = frame[[f"t{i}" for i in range(6)]].to_numpy(dtype=float)
    wind = frame[[f"w{i}" for i in range(6)]].to_numpy(dtype=float)
    return np.column_stack([
        np.ones(len(frame)), np.eye(48)[hour + 24 * weekend], np.eye(12)[month - 1],
        temp, np.maximum(12 - temp, 0), wind, np.clip((wind - 3) / 10, 0, 1) ** 2,
    ])


def fit(x, y):
    # Frozen F001 specification includes the intercept in the penalty.
    return np.linalg.solve(x.T @ x + 2 * np.eye(x.shape[1]), x.T @ y)


def metrics(y, pred):
    high = y >= 16500
    alert = pred >= 16500
    return dict(n=len(y), mae_mw=round(float(np.abs(pred - y).mean()), 2),
                correlation=round(float(np.corrcoef(pred, y)[0, 1]), 4),
                actual_high=int(high.sum()), predicted_high=int(alert.sum()),
                hits=int((alert & high).sum()))


def evaluate(power, archive, leads):
    # Keep the original complete-case filter including nuclear availability.
    data = power.join(archive).dropna()
    y = data["load"] - data["wind_onshore"]
    train = y.loc[y.index < SPLIT]
    test = y.loc[y.index >= SPLIT]
    beta = fit(design(data.loc[train.index]), train.to_numpy())
    frames = {"short": archive, **leads}
    for frame in frames.values():
        test = test.loc[test.index.intersection(frame.dropna().index)]
    if train.empty or len(test) < 2:
        raise ValueError("Insufficient common hours")
    baseline = train.groupby(list(calendar(train.index))).mean()
    keys = pd.MultiIndex.from_arrays(calendar(test.index))
    pred = baseline.reindex(keys).to_numpy()
    if not np.isfinite(pred).all():
        raise ValueError("Unseen calendar group")
    result = {"train": len(train), "calendar": metrics(test.to_numpy(), pred)}
    for label, frame in frames.items():
        result[label] = metrics(test.to_numpy(), design(frame.loc[test.index]) @ beta)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Require cached input")
    args = parser.parse_args()
    print(json.dumps(evaluate(energy(args.offline), weather(0, args.offline),
                              {f"D+{i}": weather(i, args.offline) for i in (1, 7)}),
                     indent=2, allow_nan=False))
