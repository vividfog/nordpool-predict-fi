"""One independent fit per origin and feature subset, using cached F007 inputs."""
import argparse
import time

import numpy as np
import pandas as pd

from ..F002.temperature import NAMES
from ..F006.combined import WIND
from ..F007.october import ORIGINS
from ..benchmark.inputs import CANDIDATES, SNAPSHOTS, snapshot
from ..benchmark.runner import predict, split, stations, ZONE
from ..sources import CACHE

DAYS = [*ORIGINS, *SNAPSHOTS]
KEEP = {"F008a": NAMES[:3], "F008b": NAMES[3:],
        "F008c": [*WIND.values(), "SE_NuclearMW"]}
OUT = CACHE / "F008"


def inputs(day, model):
    issue = pd.Timestamp(day + " 06:00", tz=ZONE).tz_convert("UTC")
    df = snapshot(day, True, versions={**ORIGINS, **SNAPSHOTS})
    train, future, mask = split(df, issue, stations("ws"), stations("t"))
    name = "F006c" if model == "F008c" else "F002"
    h, f = CANDIDATES[name](issue, train.index, future.index, True)
    cols = KEEP[model]
    if (not h.index.equals(train.index) or not f.index.equals(future.index)
            or not np.isfinite(f[cols]).all().all() or h[cols].isna().all().any()
            or mask.sum() != (71 if day == DAYS[-1] else 167)):
        raise ValueError("Invalid feature or time coverage")
    return issue, train.join(h[cols]), future.join(f[cols]), mask


def fit(day, model):
    start = time.monotonic()
    issue, h, f, mask = inputs(day, model)
    raw, final, trees = predict(h, f, issue, stations("ws"), stations("t"), KEEP[model])
    frame = pd.DataFrame({model: final[mask], "raw": raw[mask], "trees": trees,
                          "issue": issue, "elapsed": time.monotonic() - start},
                         index=f.index[mask])
    OUT.mkdir(exist_ok=True)
    frame.to_csv(OUT / f"{day}-{model}.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("day", choices=DAYS)
    p.add_argument("model", choices=KEEP)
    a = p.parse_args()
    fit(a.day, a.model)
