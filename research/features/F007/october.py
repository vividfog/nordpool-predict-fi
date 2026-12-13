"""Independent October origins. Fit without reading any evaluation prices."""
import argparse

import numpy as np
import pandas as pd

from ..benchmark.inputs import CANDIDATES, forecast, snapshot
from ..benchmark.runner import predict, split, stations
from ..sources import CACHE, fetch

ORIGINS = {
    "2026-10-01": "19ea0a81f6770f0033975279cc5bd046df34a6b6",
    "2026-10-08": "7ba5740914f94b9eb2fe7ba04dea6619590523ee",
    "2026-10-15": "fb524ec1192d1f6ccd858c861596fa1523a9cecc",
}
MODELS = ["A", "F002", "F006a", "F006b", "F006c"]
OUT = CACHE / "F007"


def origin(day, offline):
    issue = pd.Timestamp(day + "T03:00Z")
    df = snapshot(day, offline, versions=ORIGINS)
    parts = split(df, issue, stations("ws"), stations("t"))
    _, future, mask = parts
    if len(future) != 168 or mask.iloc[0] or not mask.iloc[1:].all():
        raise ValueError(f"Unexpected known hours for {day}")
    return issue, parts


def fit_one(day, model, offline):
    issue, (history, future, mask) = origin(day, offline)
    extras = []
    if model != "A":
        x, f = CANDIDATES[model](issue, history.index, future.index, offline)
        if (not x.index.equals(history.index) or not f.index.equals(future.index)
                or not x.columns.equals(f.columns) or not np.isfinite(f.to_numpy()).all()):
            raise ValueError("Invalid added predictors")
        history, future, extras = history.join(x), future.join(f), list(x)
    _, adjusted, trees = predict(history, future, issue, stations("ws"), stations("t"), extras)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame({model: adjusted[mask], "trees": trees},
                 index=future.index[mask]).to_csv(OUT / f"{day}-{model}.csv")


def results(offline):
    url = ("https://sahkotin.fi/prices?vat&start=2026-10-01T21:00:00Z"
           "&end=2026-10-22T21:00:00Z")
    records = pd.DataFrame(fetch(url, offline)["prices"])
    truth = pd.Series(records.value.to_numpy() / 10, index=pd.to_datetime(records.date, utc=True))
    expected = pd.date_range("2026-10-01T21:00Z", periods=504, freq="h")
    if not truth.index.equals(expected) or not np.isfinite(truth).all():
        raise ValueError("Expected 504 hourly prices")
    groups = []
    for day in ORIGINS:
        issue, (_, future, mask) = origin(day, offline)
        group = pd.DataFrame(index=future.index[mask])
        for model in MODELS:
            source = pd.read_csv(OUT / f"{day}-{model}.csv", index_col=0, parse_dates=True)
            if not group.index.equals(source.index):
                raise ValueError(day)
            group[model] = source[model]
        group["truth"] = truth.reindex(group.index)
        group["issue"] = issue
        group["lead"] = (group.index - future.index[0]).days + 1
        groups.append(group)
    return pd.concat(groups, verify_integrity=True).tz_convert("Europe/Helsinki")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("day", choices=ORIGINS)
    parser.add_argument("model", choices=MODELS + ["prepare"])
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if args.model == "prepare":
        ts, (train, test, keep) = origin(args.day, args.offline)
        forecast(ts, args.offline)
        CANDIDATES["F006c"](ts, train.index, test.index, args.offline)
        print(ts, len(train), keep.sum())
    else:
        fit_one(args.day, args.model, args.offline)
