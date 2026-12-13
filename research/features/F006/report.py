"""Summarize six paired F006 replay CSVs. No model fitting or network use."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from ..benchmark.inputs import SNAPSHOTS

MODELS = ["A", "F002", "F006a", "F006b", "F006c"]


def read(files):
    inputs = []
    for path in files:
        df = pd.read_csv(path, index_col="timestamp", parse_dates=True)
        day = path.stem
        if day not in SNAPSHOTS or not pd.to_datetime(df.issue, utc=True).eq(
                pd.Timestamp(day + "T04:00Z")).all():
            raise ValueError(f"Unknown or inconsistent origin: {day}")
        start = pd.Timestamp(day + "T23:00Z")
        expected = pd.date_range(start, periods=71 if day == "2026-12-10" else 167, freq="h")
        if not df.index.equals(expected) or not np.array_equal(df.lead, (np.arange(len(df)) + 1) // 24 + 1):
            raise ValueError("Missing or shifted paired hours")
        inputs.append(df)
    data = pd.concat(inputs, verify_integrity=True).sort_index()
    if len(data) != 906 or not np.isfinite(data[MODELS + ["truth"]]).all().all():
        raise ValueError("Expected 906 complete rows")
    data.index = data.index.tz_convert("Europe/Helsinki")
    return data


def metrics(data):
    errors = data[MODELS].sub(data.truth, axis=0)
    ae = errors.abs()
    stats = pd.DataFrame({"MAE": ae.mean(), "RMSE": (errors**2).mean()**0.5,
                          "bias": errors.mean()})
    for limit in (15, 25):
        high = data.truth >= limit
        stats[f"hits{limit}"] = data.loc[high, MODELS].ge(limit).sum()
        stats[f"false{limit}"] = data.loc[~high, MODELS].ge(limit).sum()
        stats[f"MAE{limit}"] = ae.loc[high].mean()
    full = [day for _, day in data.groupby(data.index.date) if len(day) == 24]
    for width in (3, 6):
        peaks = []
        for day in full:
            windows = day[["truth"] + MODELS].rolling(width).mean()
            best = windows.loc[windows.truth.idxmax()]
            peaks.append((best[MODELS] - best.truth).abs())
        stats[f"peak{width}"] = pd.DataFrame(peaks).mean()
    return stats


def summarize(data):
    ae = data[MODELS].sub(data.truth, axis=0).abs()
    print(metrics(data).round(4).to_string())
    for key in ("lead", "issue"):
        print(ae.groupby(data[key]).mean().round(4).to_string())
    print("D+1–5", ae[data.lead <= 5].mean().round(4).to_dict())
    print("D+6–7", ae[data.lead >= 6].mean().round(4).to_dict())
    days = ae.groupby(data.index.date).mean()
    for ref in ("A", "F002"):
        delta = ae.sub(ae[ref], axis=0)
        print("Days better than", ref, days.lt(days[ref], axis=0).sum().to_dict())
        print("MAE difference vs", ref, "when omitting each origin")
        print(pd.DataFrame({day: delta[data.issue != day].mean()
                            for day in data.issue.unique()}).T.round(4).to_string())
    for date in ("2026-12-12", "2026-12-13"):
        day = data.loc[date, ["truth"] + MODELS]
        print(date, day.mean().round(4).to_dict())
        print(day.groupby(day.index.hour // 6).mean().round(4).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    summarize(read(parser.parse_args().files))
