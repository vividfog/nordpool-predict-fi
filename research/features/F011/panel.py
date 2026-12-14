"""Reconstruct radius without using target prices. Calendar days handle the DST fold."""
import numpy as np
import pandas as pd

from .archive import DAYS, VERSIONS, ZONE, issue, snapshot
from ...hilbert.H002.cloud import groups, cutoff, neighbours
from ..F010.run import summarize, weights, SPACES
from ..benchmark.runner import pricing, stations, PRICE, PRED
from ..benchmark.inputs import CANDIDATES
from ..sources import CACHE

OUT = CACHE / "F011"


def week(day):
    start = issue(day).tz_convert(ZONE).normalize() + pd.DateOffset(days=1)
    return pd.date_range(start, start + pd.DateOffset(days=7), freq="h", inclusive="left")


def make(day):
    src = snapshot(day, True, versions=VERSIONS)
    target = week(day)
    start = target[0]
    ix = target.tz_convert("UTC")
    if src.loc[ix, PRICE].notna().iloc[1:].any():
        raise ValueError("A future price is already available")
    p = src.loc[src.index < start, PRICE].dropna()
    x = src.drop(columns=[PRICE, PRED]).rename_axis("timestamp").reset_index()
    x = pricing.add_temp(pricing.add_time(x), stations("t")).set_index("timestamp")
    x = x[pricing.cols(stations("ws"), stations("t"))]
    h, f = CANDIDATES["F006c"](issue(day), p.index, ix, True)
    x = x.join(pd.concat([h, f]))
    hist = x.loc[p.index].dropna().tz_convert(ZONE)
    q = x.loc[ix].tz_convert(ZONE)
    base = {c: len(g)**-.5 for g in groups() for c in g}
    snow = ["HydroSWE_median", "HydroSWE_p10"]
    if q[snow].isna().any().any():
        for c in pricing.hydro:
            base[c] = 0 if c in snow else 2**-.5
        q[snow] = 0
    if not np.isfinite(q.to_numpy()).all():
        raise ValueError("Missing predictors")
    ref = hist.loc[hist.index < cutoff(start)]
    scale = ref.quantile(.75) - ref.quantile(.25)
    w = pd.Series(base).reindex(x.columns) / scale.where(scale > 0, ref.std()).replace(0, 1)
    matrix = np.stack([weights(w, SPACES[m]).to_numpy()**2 for m in ("F006c", "A")], axis=1)
    y = p.reindex(hist.index).to_numpy()
    rows = []
    for t, a in q.iloc[1:].iterrows():
        sel = neighbours(hist.index, t, 0)
        dist = np.sqrt((hist.to_numpy()[sel] - a.to_numpy())**2 @ matrix)
        dates = hist.index[sel].normalize().asi8
        ratios = [summarize(d, y[sel], dates)["expansion"] for d in dist.T]
        rows.append(dict(time=t.tz_convert("UTC"), issue=day, lead=(t.date()-start.date()).days+1,
                         pred=src.at[t, PRED], radius=ratios[0], radius90=ratios[1]))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for day in DAYS:
        df = make(day)
        df.to_csv(OUT / f"{day}.csv", index=False)
        print(day, len(df), flush=True)
