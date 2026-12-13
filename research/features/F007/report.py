"""Fixed false-positive budgets and chronological threshold transfer."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ..F006.report import metrics, read
from ..benchmark.inputs import SNAPSHOTS
from .october import ORIGINS, MODELS, OUT, results

RULES = [(15, 5), (25, 1)]
POINTS = MODELS + ["nearest", "point", "nearest_pm", "point_pm"]


def attach(data, origins):
    clouds = pd.concat([pd.read_csv(OUT / f"H-{day}.csv", index_col=0, parse_dates=True)
                        for day in origins], verify_integrity=True).tz_convert(data.index.tz)
    if not clouds.index.equals(data.index):
        raise ValueError("Cloud hours mismatch")
    z = data.join(clouds)
    if not np.isfinite(z[POINTS + ["truth"]]).all().all():
        raise ValueError("Missing or invalid predictions or labels")
    return z


def scores(z, level):
    s = z[MODELS].copy()
    for name, suffix in (("H", ""), ("Hpm", "_pm")):
        s[name] = z[f"s{level}{suffix}"].fillna(-np.inf)
    return s


def threshold(s, high, pct):
    # Exclude an entire tied group if including it would exceed the budget.
    neg = s[~high].sort_values(ascending=False)
    if neg.empty or not 0 <= pct < 100:
        raise ValueError("Undefined budget")
    return neg.iloc[len(neg) * pct // 100]


def counts(s, high, boundary):
    flags = s > boundary
    return (int((flags & high).sum()), int((flags & ~high).sum()))


def compare(cal, test, level, pct):
    y, t = cal.truth >= level, test.truth >= level
    ac, at = scores(cal, level), scores(test, level)
    print("level", level, "events", int(y.sum()), int(t.sum()), "budgets",
          (~y).sum() * pct // 100, (~t).sum() * pct // 100)
    rows = {}
    for m in ac:
        b = threshold(ac[m], y, pct)
        after = threshold(at[m], t, pct)
        rows[m] = [b, *counts(ac[m], y, b), *counts(at[m], t, b),
                   *counts(at[m], t, after), after]
    return pd.DataFrame.from_dict(rows, orient="index", columns=[
        "bound", "calTP", "calFP", "transferTP", "transferFP", "rankTP", "rankFP", "posthoc"])


def describe(z):
    print(metrics(z).round(4).to_string())
    error = z[POINTS].sub(z.truth, axis=0)
    print(pd.DataFrame({"MAE": error.abs().mean(), "RMSE": (error**2).mean()**.5,
                        "bias": error.mean()}).round(4).to_string())
    for key in ["lead", "issue"]:
        print(error.abs().groupby(z[key]).mean().round(4).to_string())
    for lev, _ in RULES:
        print("No analog", lev, z[[f"s{lev}", f"s{lev}_pm"]].isna().sum().to_list())


def weekend(z):
    for date in ["2026-12-12", "2026-12-13"]:
        d = z.loc[date].iloc[18:][["truth", *POINTS, "s15", "spread"]]
        print(date, d.round(3).to_string())
        print("mean", d.mean().round(4).to_dict())
        print("MAE", d.sub(d.truth, axis=0).abs().mean().round(4).to_dict())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path, help="Six F006 replay files")
    p.add_argument("--offline", action="store_true")
    args = p.parse_args()
    cal = attach(results(args.offline), ORIGINS)
    old = attach(read(args.files), SNAPSHOTS)
    test = old.iloc[:-71]
    if len(cal) != 501 or cal.index.max() >= test.index.min():
        raise ValueError("Unexpected calibration dates")
    describe(cal)
    describe(test)
    for level, pct in RULES:
        print(compare(cal, test, level, pct).to_string())
    weekend(old)
    from ...hilbert.H002.check import confidence
    for block in (cal, test):
        confidence(block)
