"""Diagnostic scenarios for one fitted F004a model. Never feed into production."""
import argparse

import pandas as pd

from ..benchmark.inputs import SNAPSHOTS, actuals, snapshot
from ..benchmark.runner import (PRED, booster_predict, compute_spike_risk_hours, pricing,
                                split, stations, train_model)
from ..sources import CACHE, energy
from .nuclear import frozen


def scenarios(day, offline):
    issue = pd.Timestamp(day + "T04:00Z")
    ws, temp = stations("ws"), stations("t")
    train, future, eligible = split(snapshot(day, offline), issue, ws, temp)
    nuclear = energy(offline).nuclear
    past, ahead = frozen(nuclear, issue, train.index, future.index)
    key = "SE_NuclearMW"
    columns = ws + [key]
    model = train_model(train.join(past).rename_axis("timestamp").reset_index(), columns, temp)

    def predict(level):
        frame = future.rename_axis("timestamp").reset_index()
        frame = pricing.add_temp(pricing.add_time(frame), temp)
        frame[key] = level
        frame[PRED] = booster_predict(model, frame[pricing.cols(columns, temp)])
        risk = compute_spike_risk_hours(frame, now=issue)
        return risk[PRED].where(~risk.is_spike_risk_hour,
                                (risk[PRED] * risk.wind_multiplier).round(2)).to_numpy()

    result = ahead.copy()
    result["B"] = predict(ahead[key].to_numpy())
    for level in (2500, 3500, 4500, 5500, 6500):
        result[str(level)] = predict(level)
    result["actualMW"] = nuclear.reindex(future.index)
    result["oracle"] = predict(result.actualMW.to_numpy())
    result["oracle"] = result.oracle.where(result.actualMW.notna())
    result["truth"] = actuals(offline).reindex(result.index)
    return result.loc[eligible]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", choices=SNAPSHOTS)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    output = CACHE / "F004" / pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True)
    scenarios(args.day, args.offline).to_csv(output / (args.day + ".csv"))
    print(output)
