"""One paired production-model replay per forecast origin."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

from ..sources import CACHE
from .inputs import END

os.environ["LOG_FOLDER_PATH"] = str(CACHE / "logs")
from util import features_pricing as pricing
from util.spike_risk import compute_spike_risk_hours
from util.train_xgb import train_model
from util.xgb_utils import booster_predict

PRICE = "Price_cpkWh"
PRED = "PricePredict_cpkWh"
ZONE = "Europe/Helsinki"


def stations(kind):
    template = Path(pricing.__file__).resolve().parents[1] / ".env.local.template"
    prefix = f"FMISID_{kind.upper()}="
    line = next(s for s in template.read_text().splitlines() if s.startswith(prefix))
    return [kind + "_" + s.strip() for s in line.split('"')[1].split(",")]


def split(df, issue, ws, temp):
    start = issue.tz_convert(ZONE).normalize() + pd.DateOffset(days=1)
    index = pd.date_range(start, start + pd.DateOffset(days=7), freq="h",
                          inclusive="left").tz_convert("UTC")
    future = df.loc[index].copy()
    known = future[PRICE].notna()
    if known.iloc[1:].any():
        raise ValueError("Unexpected known prices beyond first midnight")
    future[PRICE] = np.nan
    train = df.loc[df.index < index[0]].copy()
    for col in ("WindPowerCapacityMW", "NuclearPowerMW", "ImportCapacityMW"):
        train[col] = train[col].ffill()
    required = ["NuclearPowerMW", "ImportCapacityMW", PRICE, "WindPowerMW", "holiday"]
    train = train.dropna(subset=required + pricing.solar + pricing.hydro + temp + ws)
    return train, future, ~known & (index < END)


def predict(train, future, issue, ws, temp, extra=()):
    # pricing.cols appends ws verbatim. Keep temperature statistics unchanged.
    columns = ws + list(extra)
    model = train_model(train.rename_axis("timestamp").reset_index(), columns, temp)
    frame = future.rename_axis("timestamp").reset_index()
    frame = pricing.add_temp(pricing.add_time(frame), temp)
    frame[PRED] = booster_predict(model, frame[pricing.cols(columns, temp)])
    risk = compute_spike_risk_hours(frame, now=issue)
    adjusted = risk[PRED].where(~risk.is_spike_risk_hour,
                                (risk[PRED] * risk.wind_multiplier).round(2))
    return frame[PRED].to_numpy(), adjusted.to_numpy(), model.get_booster().num_boosted_rounds()


def replay(df, issue, candidate, offline):
    ws, temp = stations("ws"), stations("t")
    train, future, eligible = split(df, issue, ws, temp)
    past, ahead = candidate(issue, train.index, future.index, offline)
    if (not past.index.equals(train.index) or not ahead.index.equals(future.index)
            or not past.columns.equals(ahead.columns) or not past.columns.is_unique
            or past.empty or set(past) & (set(df) | set(pricing.cols(ws, temp)))
            or past.isna().all().any() or not np.isfinite(ahead.to_numpy()).all()):
        raise ValueError("Invalid candidate columns or timestamps")
    out = pd.DataFrame({"stored": future[PRED], "issue": issue, "train_n": len(train)})
    local = future.index.tz_convert(ZONE).tz_localize(None).normalize()
    out["lead"] = (local - local[0]).days + 1
    for label, x, f, extra in (("A", train, future, []),
                               ("B", train.join(past), future.join(ahead), list(past))):
        raw, final, trees = predict(x, f, issue, ws, temp, extra)
        out[label + "_raw"], out[label], out[label + "_trees"] = raw, final, trees
    return out.loc[eligible].rename_axis("timestamp")
