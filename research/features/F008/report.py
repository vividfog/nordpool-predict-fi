"""Paired F008 report using F007 calibration and evaluation windows."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ..F006.report import read, MODELS
from ..F007.october import results
from ..F007.report import RULES, counts, threshold
from .run import DAYS, KEEP, OUT, ZONE

ALL = MODELS + list(KEEP)


def join(z, candidate, name):
    if (not candidate.index.equals(z.index) or not z.index.is_unique
            or not pd.to_datetime(candidate.issue, utc=True).equals(pd.to_datetime(z.issue, utc=True))
            or not np.isfinite(candidate[name]).all()):
        raise ValueError(f"Unpaired forecast {name}")
    return z.join(candidate[[name]])


def data(files):
    z = pd.concat([results(True), read(files)], verify_integrity=True)
    z["issue"] = pd.to_datetime(z.issue, utc=True)
    for m in KEEP:
        rows = [pd.read_csv(OUT / f"{day}-{m}.csv", index_col=0, parse_dates=True) for day in DAYS]
        c = pd.concat(rows, verify_integrity=True).tz_convert(ZONE)
        z = join(z, c, m)
    if len(z) != 1407 or z.issue.nunique() != 9 or not np.isfinite(z[ALL + ["truth"]]).all().all():
        raise ValueError("Incomplete sample")
    return z.iloc[:501], z.iloc[501:-71], z.iloc[-71:]


def stats(z):
    e = z[ALL].sub(z.truth, axis=0)
    ae = e.abs()
    df = pd.DataFrame({"MAE": ae.mean(), "RMSE": (e**2).mean()**.5, "bias": e.mean()})
    for level, pct in RULES:
        y = z.truth >= level
        for model in ALL:
            s = z[model]
            tp, fp = counts(s, y, threshold(s, y, pct))
            df.loc[model, str(level)] = f"{tp}/{fp}"
            df.loc[model, f"direct{level}"] = f"{(s[y] >= level).sum()}/{(s[~y] >= level).sum()}"
        df[f"MAE{level}"] = ae.loc[y].mean()
    return df


def robustness(z):
    ae = z[ALL].sub(z.truth, axis=0).abs()
    delta = ae.sub(ae.F002, axis=0)
    by = delta.groupby(z.issue).mean()
    omit = pd.DataFrame([delta.loc[z.issue != d].mean() for d in by.index])
    return pd.DataFrame({"MAE": ae.mean(), "delta": delta.mean(), "wins": (by < 0).sum(),
                         "omit_min": omit.min(), "omit_max": omit.max()})


def transfer(cal, test):
    df = pd.DataFrame(index=ALL)
    for level, pct in RULES:
        for m in ALL:
            b = threshold(cal[m], cal.truth >= level, pct)
            tp, fp = counts(test[m], test.truth >= level, b)
            df.loc[m, f"transfer{level}"] = f"{tp}/{fp}"
    return df


def report(cal, test, last):
    for z in (cal, test):
        print(stats(z).round(4).to_string())
        ae = z[ALL].sub(z.truth, axis=0).abs()
        for key in ("lead", "issue"):
            print(ae.groupby(z[key]).mean().round(4).to_string())
    print(robustness(pd.concat([cal, test])).join(transfer(cal, test)).round(4).to_string())
    evening = last.loc[(last.index.day >= 12) & (last.index.hour >= 18)]
    print(evening[["truth", *ALL]].groupby(evening.index.date).mean().round(4).to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path, help="F006 CSVs")
    report(*data(p.parse_args().files))
