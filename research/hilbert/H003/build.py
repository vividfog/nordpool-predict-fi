"""Rebuild the blinded H003 evidence table from the frozen 3 December snapshot."""
import sqlite3

import numpy as np
import pandas as pd

from ..H002.cloud import (PRICE, PRED, ZONE, bins, cutoff, frames, groups,
                          neighbours, snapshot, stations)
from ...features.sources import CACHE

DAY = "2026-12-03"
TARGET = pd.Timestamp("2026-12-09 12:00", tz=ZONE)
OUT = CACHE / "H003"


def original_distances(b):
    """H001 distances. Input contains historical rows followed by the masked query."""
    x, q = b.iloc[:-1], b.iloc[-1]
    blocks = groups()[:9] + [["WindPowerCapacityMW"]]
    if set(sum(blocks, [])) != set(b) or len(b.columns) != 84:
        raise ValueError("Unexpected feature set")
    scale = x.quantile(.75) - x.quantile(.25)
    scale = scale.where(scale > 0, x.std()).fillna(1).replace(0, 1)
    weights = pd.Series({c: 1 / (len(g) * len(blocks)) for g in blocks for c in g})
    sq = ((x - q) / scale).pow(2).mul(weights)
    level = b[stations("t")].mean(axis=1)
    centered = b[stations("t")].sub(level, axis=0)
    shape = np.sqrt((centered - centered.iloc[-1]).pow(2).mean(axis=1))
    supply = b[["WindPowerMW", "NuclearPowerMW", "ImportCapacityMW"]].sum(axis=1, min_count=3)
    d4 = np.sqrt((shape / .75)**2 + ((level - level.iloc[-1]) / 3)**2
                 + ((b.NuclearPowerMW - q.NuclearPowerMW) / 400)**2
                 + ((supply - supply.iloc[-1]) / 800)**2)
    return b.assign(D84=np.sqrt(sq.sum(axis=1, min_count=84)), missing84=b.isna().sum(axis=1),
                    shape=shape, supply=supply, D4=d4)


def build():
    src = snapshot(DAY, True).tz_convert(ZONE)
    mask = neighbours(src.index, TARGET, 1) & src[PRICE].notna()
    old = src.loc[mask, PRICE]
    if old.index.max() >= cutoff(TARGET):
        raise ValueError("History cutoff violated")
    clean = src.drop(columns=[PRICE, PRED])
    b = original_distances(pd.concat([clean.loc[old.index], clean.loc[[TARGET]]]))
    hist, future, _, weights = frames(DAY, True)
    full = pd.concat([hist, future.loc[[TARGET]]])
    b = b.join(full[[c for c in full if c not in b]])
    b["D100"] = np.sqrt(((full - future.loc[TARGET]) * weights).pow(2).sum(axis=1, min_count=100))
    b["price"] = old
    b["bin"] = pd.Series(bins(old.to_numpy()), index=old.index)
    b["exact"] = (b.index.hour == TARGET.hour).astype(int)
    b["workday"] = ((b.index.weekday < 5) & (b.holiday == 0)).astype(int)
    b["local"] = b.index.strftime("%Y-%m-%d %H")
    b.index = [f"R{i}" for i in range(len(old))] + ["Q"]
    if b.filter(regex="(?i)predict|cpkwh").shape[1] or b.loc["Q", ["price","bin"]].notna().any():
        raise ValueError("Unmasked output")
    return b


if __name__ == "__main__":
    data = build()
    OUT.mkdir(exist_ok=True)
    data.to_csv(OUT / "all.csv")
    with sqlite3.connect(OUT / "blind.db") as db:
        data.to_sql("obs", db, index_label="id", if_exists="replace")
    print(data.groupby("bin").agg({"price":"size","exact":"sum","D84":"count","D100":"count"})
          .reindex(range(-1, 21), fill_value=0))
