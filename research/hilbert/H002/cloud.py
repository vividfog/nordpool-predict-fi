"""Price-conditioned neighbours, without a fitted price model."""
import argparse

import numpy as np
import pandas as pd

from ...features.F002.temperature import NAMES
from ...features.F006.combined import WIND
from ...features.F007.october import ORIGINS, OUT
from ...features.benchmark.inputs import CANDIDATES, SNAPSHOTS, snapshot
from ...features.benchmark.runner import PRED, PRICE, ZONE, pricing, stations


def groups():
    return [stations("t"), stations("ws"), pricing.eu_wind, pricing.solar, pricing.hydro,
            ["ImportCapacityMW", *pricing.border], ["WindPowerMW"], ["NuclearPowerMW"],
            ["holiday"], ["year", "day_of_week_sin", "day_of_week_cos", "hour_sin", "hour_cos"],
            pricing.temp, NAMES, list(WIND.values()), ["SE_NuclearMW"]]


def cutoff(t):
    return min(t.normalize() - pd.DateOffset(days=7), t - pd.Timedelta(days=7))


def bins(p):
    return np.where(p < 0, -1, np.where(p > 100, 20, np.minimum(p // 5, 19))).astype(int)


def frames(day, offline):
    issue = pd.Timestamp(day, tz=ZONE) + pd.Timedelta(hours=6)
    issue = issue.tz_convert("UTC")
    start = issue.tz_convert(ZONE).normalize() + pd.DateOffset(days=1)
    target = pd.date_range(start, periods=168, freq="h").tz_convert("UTC")
    src = snapshot(day, offline, versions={**SNAPSHOTS, **ORIGINS})
    old = src.loc[src.index < start, PRICE].dropna()
    x = src.drop(columns=[PRICE, PRED]).rename_axis("timestamp").reset_index()
    x = pricing.add_temp(pricing.add_time(x), stations("t")).set_index("timestamp")
    x = x[pricing.cols(stations("ws"), stations("t"))]
    h, f = CANDIDATES["F006c"](issue, old.index, target, offline)
    x = x.join(pd.concat([h, f]))
    weights = {c: len(g)**-0.5 for g in groups() for c in g}
    if len(weights) != 100 or set(weights) != set(x):
        raise ValueError("Unexpected coordinate set")
    hist = x.loc[old.index].dropna().tz_convert(ZONE)
    query = x.loc[target].tz_convert(ZONE)
    if day == "2026-10-01":
        missing = ["HydroSWE_median", "HydroSWE_p10"]
        if not query[missing].isna().all().all():
            raise ValueError("Unexpected snow data")
        for c in pricing.hydro:
            weights[c] = 0 if c in missing else 2**-0.5
    if not np.isfinite(query.loc[:, pd.Series(weights).gt(0)].to_numpy()).all():
        raise ValueError("Incomplete target")
    query = query.fillna(0)  # Only zero-weight columns can be missing.
    ref = hist.loc[hist.index < cutoff(start)]
    scale = ref.quantile(.75) - ref.quantile(.25)
    scale = scale.where(scale > 0, ref.std()).replace(0, 1)
    return hist, query, old.reindex(hist.index), pd.Series(weights).reindex(x.columns) / scale


def neighbours(times, t, radius):
    delta = (times.hour - t.hour + 12) % 24 - 12
    return (times < cutoff(t)) & (abs(delta) <= radius)


def rank(hist, q, prices, weights, radius):
    rows = hist.loc[neighbours(hist.index, q.name, radius)]
    diff = (rows.to_numpy() - q.to_numpy()) * weights.to_numpy()
    d = np.sqrt(np.einsum("ij,ij->i", diff, diff))
    p = prices.loc[rows.index].to_numpy()
    return pd.DataFrame({"d": d, "price": p, "bin": bins(p)}, index=rows.index).sort_values(
        "d", kind="stable")


def score(r):
    close = r.loc[~r.index.normalize().duplicated()].head(5)
    if len(close) < 5:
        raise ValueError("Too few dates")
    out = {"point": close.price.median(), "nearest": r.price.iloc[0], "spread": close.price.max() - close.price.min()}
    for level in (15, 25):
        high = r.price >= level
        out[f"s{level}"] = r.d[~high].min() - r.d[high].min()
    return out


def sweep(r):
    g = r.groupby("bin")
    return pd.DataFrame({"n": g.size(), "dates": g.price.apply(lambda s: s.index.normalize().nunique()),
                         "min_d": g.d.min(), "nearest": g.price.first(),
                         "time": g.d.idxmin()}).reindex(range(-1, 21)).fillna({"n": 0, "dates": 0})


def run(day, offline, hour=None, radius=0):
    hist, query, prices, weights = frames(day, offline)
    if hour:
        q = query.loc[pd.Timestamp(hour, tz=ZONE)]
        r = rank(hist, q, prices, weights, radius)
        print(sweep(r).to_string())
        print(q.to_string())
        print(r.join(hist).to_csv())
        return
    query = query.iloc[1:72 if day == "2026-12-10" else 168]
    out = {}
    for window in (0, 1):
        out[window] = pd.DataFrame([score(rank(hist, q, prices, weights, window))
                                    for _, q in query.iterrows()], index=query.index)
    result = pd.concat([out[0], out[1].add_suffix("_pm")], axis=1)
    print(day, len(hist), len(result), result.isna().sum().to_dict(), flush=True)
    OUT.mkdir(exist_ok=True)
    result.tz_convert("UTC").to_csv(OUT / f"H-{day}.csv")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--offline", action="store_true")
    p.add_argument("--day", choices=[*ORIGINS, *SNAPSHOTS])
    p.add_argument("--hour", help="Local date and hour for a raw sweep. Requires --day.")
    p.add_argument("--radius", type=int, choices=[0, 1], default=0)
    a = p.parse_args()
    if a.hour and not a.day:
        p.error("--hour needs --day")
    for day in ([a.day] if a.day else [*ORIGINS, *SNAPSHOTS]):
        run(day, a.offline, a.hour, a.radius)
