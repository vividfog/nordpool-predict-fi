"""Evaluate three additions against a saved, matching F002 benchmark run."""
import argparse
from pathlib import Path

import pandas as pd

from ..benchmark.inputs import CANDIDATES, SNAPSHOTS, actuals, snapshot
from ..benchmark.runner import PRED, predict, split, stations
from ..sources import CACHE


def run(day, baseline, offline):
    issue = pd.Timestamp(day + "T04:00Z")
    ws, temp = stations("ws"), stations("t")
    train, future, eligible = split(snapshot(day, offline), issue, ws, temp)
    ref = pd.read_csv(baseline, index_col="timestamp", parse_dates=True)
    truth = actuals(offline).reindex(future.index[eligible])
    if (not ref.index.equals(truth.index) or not pd.to_datetime(ref.issue, utc=True).eq(issue).all()
            or not ref.train_n.eq(len(train)).all() or truth.isna().any()
            or not (ref.truth - truth).abs().lt(1e-6).all()
            or not (ref.stored - future.loc[eligible, PRED]).abs().lt(1e-6).all()):
        raise ValueError("F002 baseline does not match this origin")
    out = ref[["truth", "stored", "issue", "lead", "A", "B"]].rename(columns={"B": "F002"})
    folder = CACHE / "F006" / pd.Timestamp.now(tz="UTC").strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True)
    for variant in ("F006a", "F006b", "F006c"):
        past, ahead = CANDIDATES[variant](issue, train.index, future.index, offline)
        if not (train.index.equals(past.index) and future.index.equals(ahead.index)
                and past.columns.equals(ahead.columns) and not ahead.isna().any().any()):
            raise ValueError("Invalid feature alignment")
        raw, prices, trees = predict(train.join(past), future.join(ahead), issue, ws, temp, list(past))
        out[variant] = prices[eligible]
        out[variant + "_raw"] = raw[eligible]
        out[variant + "_trees"] = trees
        out.to_csv(folder / (day + ".csv"))
        print(day, variant, trees, (out[variant] - out.truth).abs().mean(), folder, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", choices=SNAPSHOTS)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    run(args.day, args.baseline, args.offline)
