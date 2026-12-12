"""Run from the repository root with python -m research.features.benchmark."""
import argparse
import json
from datetime import datetime, timezone
from time import perf_counter

import numpy as np
import pandas as pd
import xgboost

from ..sources import CACHE
from .inputs import CANDIDATES, SNAPSHOTS, actuals, snapshot
from .runner import replay


def score(frame):
    if frame.empty or not np.isfinite(frame[["truth", "stored", "A", "B", "A_raw", "B_raw"]]).all().all():
        raise ValueError("Missing or non-finite matched values")
    result = {"n": len(frame)}
    for label in ("stored", "A", "B", "A_raw", "B_raw"):
        err = frame[label] - frame.truth
        row = dict(mae=float(err.abs().mean()), rmse=float(np.sqrt((err**2).mean())),
                   bias=float(err.mean()))
        for limit in (15, 25):
            high = frame.truth >= limit
            alert = frame[label] >= limit
            row[str(limit)] = dict(actual=int(high.sum()), hits=int((alert & high).sum()),
                                   false=int((alert & ~high).sum()),
                                   mae=float(err[high].abs().mean()) if high.any() else None)
        result[label] = row
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", choices=CANDIDATES, default="F001")
    parser.add_argument("--days", nargs="+", choices=SNAPSHOTS, default=list(SNAPSHOTS))
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    if len(set(args.days)) != len(args.days):
        parser.error("Duplicate forecast origin")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    folder = CACHE / "benchmark" / args.candidate / stamp
    folder.mkdir(parents=True)
    print(f"Output: {folder}", flush=True)
    rows = []
    summary = {"candidate": args.candidate, "xgboost": xgboost.__version__, "origins": {}}
    for day in args.days:
        issue = pd.Timestamp(day + "T04:00Z")
        source = snapshot(day, args.offline)
        start = perf_counter()
        frame = replay(source, issue, CANDIDATES[args.candidate], args.offline)
        elapsed = perf_counter() - start
        frame["truth"] = actuals(args.offline).reindex(frame.index)
        entry = dict(sha=SNAPSHOTS[day], seconds=elapsed, metrics=score(frame))
        frame.to_csv(folder / (day + ".csv"))
        summary["origins"][day] = entry
        rows.append(frame)
        combined = pd.concat(rows)
        summary["all"] = score(combined)
        summary["lead"] = {str(n): score(block) for n, block in combined.groupby("lead")}
        summary["complete"] = len(rows) == len(args.days)
        (folder / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False),
                                             encoding="utf-8")
        print(day, "MAE", {k: round(entry["metrics"][k]["mae"], 4)
                            for k in ("stored", "A", "B")}, flush=True)


if __name__ == "__main__":
    main()
