"""Descriptive comparisons, conditioned on information available before delivery."""
import numpy as np
from .report import panel, replay, features, NEW


def matched(x, keys):
    g = x.groupby([*keys, "radiusWide"]).ae
    means = g.mean().unstack().dropna()
    n = g.size().unstack().loc[means.index]
    weight = n.min(axis=1)
    return len(n), weight.sum(), np.average(means, axis=0, weights=weight)


def check(z, warm):
    x = features(z)
    x = x[x.issue.isin(sorted(x.issue.unique())[warm:])].copy()
    x["ae"] = (x.pred-x.truth).abs()
    x["big"] = x.ae >= 10
    print(x.groupby("radiusWide").agg({"ae":["size","mean"], "big":["sum","mean"]}))
    for keys in [["price","long"], ["price","lead"], ["price","lead","issue"]]:
        print(keys, matched(x, keys))
    for day, part in x.groupby("issue"):
        print(day, matched(part, ["price","lead"]))


if __name__ == "__main__":
    z = panel()
    check(z, 4)
    check(z[z.issue.isin(NEW)], 4)
    check(replay(z), 3)
