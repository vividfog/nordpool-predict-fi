"""Estimate Finnish demand from a frozen weather and calendar snapshot."""
import numpy as np
import pandas as pd

from ..sources import fetch

KEY = "FI_LoadMW"


def load_mw(offline):
    data = fetch("https://api.energy-charts.info/v2/public_power?country=fi"
                 "&start=2023-01-01&end=2026-12-11", offline)["data"]
    index = pd.to_datetime([row["timestamp"] for row in data], utc=True)
    return pd.Series([row["values"].get("load") for row in data], index=index).resample("h").mean()


def design(frame):
    local = frame.index.tz_convert("Europe/Helsinki")
    temp = frame.filter(regex=r"^t_[0-9]+$").to_numpy(dtype=float)
    holiday = frame.holiday.to_numpy()
    if temp.shape[1] != 29 or not np.isfinite(temp).all() or not np.isfinite(holiday).all():
        raise ValueError("Expected 29 temperatures and a holiday code for every hour")
    slot = local.dayofweek * 24 + local.hour
    return np.column_stack([
        np.ones(len(frame)), np.eye(168)[slot], np.eye(12)[local.month - 1],
        holiday == 1, holiday == 3, (local.year - 2023) + local.dayofyear / 365.25,
        temp, np.maximum(12 - temp, 0), np.maximum(-5 - temp, 0),
    ])


def build(issue, history, future, frame, observed):
    cutoff = issue.normalize() - pd.Timedelta(days=1)
    target = observed.reindex(history).where(history < cutoff)
    visible = target.notna().to_numpy()
    if not visible.any() or history.max() >= future.min():
        raise ValueError("Invalid training window")
    x = design(frame.loc[history])
    train = x[visible]
    penalty = np.eye(x.shape[1]) * 2
    penalty[0, 0] = 0
    beta = np.linalg.solve(train.T @ train + penalty, train.T @ target[visible].to_numpy())
    past = target.where(visible, x @ beta)
    ahead = design(frame.loc[future]) @ beta
    return past.to_frame(KEY), pd.DataFrame({KEY: ahead}, index=future)
