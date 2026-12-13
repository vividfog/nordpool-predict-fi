"""Frozen H002 geometry. Build all rankings before joining evaluation labels."""
import numpy as np
import pandas as pd

from ...hilbert.H002.cloud import frames, bins, neighbours, groups
from ..F007.october import ORIGINS, results
from ..F006.report import read
from ..benchmark.inputs import SNAPSHOTS
from ..sources import CACHE

OUT = CACHE / "F010"
T, W, N = groups()[-3:]
SPACES = {"A": [], "F008a": T[:3], "F008b": T[3:], "F002": T,
          "F006a": T + N, "F006b": T + W, "F006c": T + W + N}


def weights(w, extra):
    # Re-normalize a retained temperature subgroup to unit group weight.
    v = w.copy()
    v.loc[list(set(T + W + N) - set(extra))] = 0
    n = len(set(T) & set(extra))
    if n:
        v.loc[T] *= (len(T) / n)**.5
    return v


def summarize(d, p, dates):
    order = np.argsort(d, kind="stable")
    keep = order[np.sort(np.unique(dates[order], return_index=True)[1])]
    first = keep[:5]
    b = bins(p)
    mins = np.full(22, np.inf)
    np.minimum.at(mins, b + 1, d)
    win = keep[0]
    own = keep[b[keep] == b[win]]
    radius = d[own[4]] / d[win] if len(own) >= 5 and d[win] > 0 else np.nan
    return dict(nearest=p[win], second=p[keep[1]], nearest_day=dates[win],
                d=d[win], spread=np.ptp(p[first]), expansion=radius,
                **{f"b{i-1}": v for i, v in enumerate(mins)})


def origin(day):
    h, q, p, w = frames(day, True)
    matrix = np.stack([weights(w, s).to_numpy()**2 for s in SPACES.values()], axis=1)
    rows = []
    for t, a in q.iloc[1:72 if day == "2026-12-10" else 168].iterrows():
        ix = neighbours(h.index, t, 0)
        distances = np.sqrt((h.to_numpy()[ix] - a.to_numpy())**2 @ matrix)
        dates = h.index[ix].normalize().asi8
        for model, d in zip(SPACES, distances.T):
            rows.append(dict(issue=day, time=t.tz_convert("UTC"), model=model,
                             **summarize(d, p.to_numpy()[ix], dates)))
    return pd.DataFrame(rows)


def evaluate(df, truth):
    d = df[[f"b{i}" for i in range(-1, 21)]].to_numpy()
    y = truth.reindex(df.time).to_numpy()
    if not np.isfinite(y).all():
        raise ValueError("Missing truth")
    target = bins(y) + 1
    own = d[np.arange(len(y)), target]
    rival = d.copy()
    rival[np.arange(len(y)), target] = np.inf
    other = rival.min(axis=1)
    rank = 1 + (rival <= own[:, None]).sum(axis=1)
    valid = np.isfinite(own)
    return df.assign(truth=y, bucket=target-1, rank=np.where(valid, rank, np.nan),
                     top1=rank == 1, top3=rank <= 3, missing=~valid,
                     margin=1 - own / other, flip=bins(df.nearest) != bins(df.second),
                     error=abs(y-df.nearest), far=abs(y-df.nearest) >= 10,
                     high=df.nearest >= 15, sparse=df.expansion.isna())


def run():
    OUT.mkdir(exist_ok=True)
    for day in [*ORIGINS, *SNAPSHOTS]:
        origin(day).to_csv(OUT / f"{day}.csv", index=False)
        print(day, flush=True)
    truth = pd.concat([results(True).truth, read((CACHE/"F006").glob("*/*.csv")).truth],
                      verify_integrity=True)
    all_rows = []
    for day in [*ORIGINS, *SNAPSHOTS]:
        a = pd.read_csv(OUT / f"{day}.csv", parse_dates=["time"])
        ref = pd.read_csv(CACHE / "F007" / f"H-{day}.csv", index_col=0, parse_dates=True)
        for model in SPACES:
            block = a[a.model == model].set_index("time")
            if not block.index.equals(ref.index):
                raise ValueError("Misaligned dates")
        np.testing.assert_allclose(block.nearest, ref.nearest)
        all_rows.append(a)
    z = evaluate(pd.concat(all_rows, ignore_index=True), truth)
    if len(z) != 1407 * len(SPACES):
        raise ValueError("Incomplete panel")
    z.to_csv(OUT / "scores.csv", index=False)


if __name__ == "__main__":
    run()
