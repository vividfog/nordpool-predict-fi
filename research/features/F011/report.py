"""Walk-forward intervals around frozen XGBoost point predictions."""
import numpy as np
import pandas as pd

from .archive import DAYS, NEW, VERSIONS, issue, snapshot
from .panel import OUT, PRICE, ZONE, week
from ..F007.october import results
from ..F006.report import read
from ..sources import CACHE


def panel():
    truth = snapshot("2026-12-10", True, versions=VERSIONS)[PRICE]
    rows = []
    for day in DAYS:
        a = pd.read_csv(OUT / f"{day}.csv", parse_dates=["time"]).set_index("time")
        if not a.index.equals(week(day)[1:].tz_convert("UTC")) or not a.issue.eq(day).all():
            raise ValueError(day)
        a["truth"] = truth.reindex(a.index)
        rows.append(a)
    z = pd.concat(rows, verify_integrity=True)
    if not np.isfinite(z[["pred", "truth"]]).all().all():
        raise ValueError("Missing price")
    return z


def replay(z):
    old = pd.concat([results(True), read((CACHE/"F006").glob("*/*.csv"))])
    part = z.loc[z.index.isin(old.index)].copy()
    check = old.reindex(part.index)
    np.testing.assert_allclose(part.truth, check.truth, atol=.0001)
    part["pred"] = check.F002
    return part


def features(z):
    x = z.copy()
    x["price"] = np.floor(x.pred / 5)
    x["long"] = x.lead > 3
    for name in ("radius", "radius90"):
        x[name] = x[name].fillna(np.inf)
        x[name+"Wide"] = x[name] > 1.25
    return x


def prior(x, day):
    # Exclude the entire local issue day, even when its prices were known.
    limit = issue(day).tz_convert(ZONE).normalize()
    return x.loc[(x.issue < day) & (x.index < limit)]


def bounds(train, target, keys):
    residual = train.truth - train.pred
    global_q = residual.quantile([.1, .9]).to_numpy()
    q = np.tile(global_q, (len(target), 1))
    for k in range(1, len(keys)+1):
        cols = keys[:k]
        g = residual.groupby([train[c] for c in cols])
        stats = g.quantile([.1,.9]).unstack()
        stats["n"] = g.size()
        match = target[cols].join(stats, on=cols)
        weight = (match.n.fillna(0) / (match.n.fillna(0)+30)).to_numpy()[:, None]
        q += weight * (match[[.1,.9]].fillna(0).to_numpy()-q)
    return target.pred.to_numpy()[:,None] + q


def score(y, lo, hi):
    return hi-lo + 10*(np.maximum(lo-y,0)+np.maximum(y-hi,0))


def backtest(z, warm):
    x = features(z)
    sections = []
    for day in sorted(x.issue.unique())[warm:]:
        tr = prior(x, day)
        test = x[x.issue == day]
        for name, keys in [("price", ["price"]), ("base", ["long","price"]),
                           ("H100", ["long","price","radiusWide"]),
                           ("H90", ["long","price","radius90Wide"])]:
            lo, hi = bounds(tr, test.drop(columns="truth"), keys).T
            y = test.truth
            sections.append(test.assign(method=name, width=hi-lo, cover=(lo<=y)&(y<=hi),
                below=y<lo, above=y>hi, loss=score(y, lo, hi), ae=abs(y-test.pred)))
    return pd.concat(sections)


def summary(z):
    print(z.groupby("method")[["loss","cover","width","below","above","ae"]].mean().round(4))
    a = z.groupby(["issue","method"]).loss.mean().unstack()
    print(a.round(3))
    print("wins", a.lt(a.base, axis=0).sum().to_dict())
    x = z[z.method == "base"]
    print(x.groupby("radiusWide").ae.agg(["size","mean"]))
    print(x.groupby(["long","price","radiusWide"]).ae.agg(["size","mean"]).unstack().round(3))
    print(x.groupby("lead").ae.mean().round(3))


if __name__ == "__main__":
    z = panel()
    bt = backtest(z, 4)
    for subset in [bt, bt[bt.issue.isin(NEW)], bt[~bt.issue.isin(NEW)], backtest(replay(z),3)]:
        summary(subset)
