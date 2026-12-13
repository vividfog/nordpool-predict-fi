"""One origin, one fitted price model, separate load forecast and hindsight scores."""
import argparse

import pandas as pd

from ..benchmark.inputs import SNAPSHOTS, actuals, f005, snapshot
from ..benchmark.runner import (PRED, booster_predict, compute_spike_risk_hours, pricing,
                                split, stations, train_model)
from ..sources import CACHE
from .demand import KEY, load_mw


def evaluate(day, offline):
    issue = pd.Timestamp(day + "T04:00Z")
    ws, temp = stations("ws"), stations("t")
    train, future, eligible = split(snapshot(day, offline), issue, ws, temp)
    past, ahead = f005(issue, train.index, future.index, offline)
    columns = ws + [KEY]
    model = train_model(train.join(past).rename_axis("timestamp").reset_index(), columns, temp)

    def predict(level):
        frame = future.rename_axis("timestamp").reset_index()
        frame = pricing.add_temp(pricing.add_time(frame), temp)
        frame[KEY] = level.to_numpy()
        frame[PRED] = booster_predict(model, frame[pricing.cols(columns, temp)])
        risk = compute_spike_risk_hours(frame, now=issue)
        return risk[PRED].where(~risk.is_spike_risk_hour,
                                (risk[PRED] * risk.wind_multiplier).round(2)).to_numpy()

    result = ahead.copy()
    result["B"] = predict(ahead[KEY])
    result["actualMW"] = load_mw(offline).reindex(future.index)
    result["oracle"] = predict(result.actualMW.fillna(result[KEY]))
    result["oracle"] = result.oracle.where(result.actualMW.notna())
    result["truth"] = actuals(offline).reindex(result.index)
    return result.loc[eligible]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", choices=SNAPSHOTS)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    output = CACHE / "F005" / pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%S%fZ")
    output.mkdir(parents=True)
    evaluate(args.day, args.offline).to_csv(output / (args.day + ".csv"))
    print(output)
