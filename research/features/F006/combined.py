"""Append southern wind and/or lagged nuclear output to the F002 features."""
import pandas as pd

from ..sources import weather
from ..F004.nuclear import f004a

WIND = {"w3": "SE_W100_Stockholm", "w4": "SE_W100_Malmo", "w5": "SE_W100_Goteborg"}


def winds(issue, history, future, offline, forecast):
    limit = issue.normalize() - pd.Timedelta(hours=6)
    archive = weather(0, offline)
    run = forecast(issue, offline)
    before = history[history < limit]
    after = history[history >= limit]
    past = pd.concat([archive.loc[before, list(WIND)], run.loc[after, list(WIND)]])
    ahead = run.loc[future, list(WIND)]
    if past.isna().any().any() or ahead.isna().any().any():
        raise ValueError("Missing wind values")
    return past.reindex(history).rename(columns=WIND), ahead.rename(columns=WIND)


def build(issue, history, future, offline, *, variant, temperature, forecast):
    if variant not in ("F006a", "F006b", "F006c"):
        raise ValueError(variant)
    args = (issue, history, future, offline)
    parts = [temperature(*args)]
    if variant in ("F006b", "F006c"):
        parts.append(winds(*args, forecast))
    if variant in ("F006a", "F006c"):
        parts.append(f004a(*args))
    return tuple(pd.concat(group, axis=1, verify_integrity=True) for group in zip(*parts))
