"""Summarize a complete F002 benchmark output directory."""
import argparse
from pathlib import Path

import pandas as pd


def mae_delta(df):
    return float((df.B - df.truth).abs().mean() - (df.A - df.truth).abs().mean())


def peak_errors(df, width):
    """MAE on the actual most expensive consecutive hours of each complete day."""
    errors = []
    for _, day in df.groupby(df.index.date):
        if len(day) != 24:
            continue
        windows = day[["truth", "A", "B"]].rolling(width).mean()
        peak = windows.loc[windows.truth.idxmax()]
        errors.append((peak[["A", "B"]] - peak.truth).abs())
    if not errors:
        raise ValueError("No complete days")
    return len(errors), pd.DataFrame(errors).mean().to_dict()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+")
    files = [p for folder in parser.parse_args().folders for p in folder.glob("*.csv")]
    frame = pd.concat([pd.read_csv(p, index_col="timestamp", parse_dates=True) for p in files],
                      verify_integrity=True).sort_index()
    frame.index = frame.index.tz_convert("Europe/Helsinki")
    if len(frame) != 906 or frame.issue.nunique() != 6 or frame[["truth", "A", "B"]].isna().any().any():
        raise ValueError("Expected the six original F002 runs")
    for col in ("issue", "lead"):
        for key, group in frame.groupby(col):
            print(col, key, len(group), mae_delta(group))
    for issue in frame.issue.unique():
        print("Without", issue, mae_delta(frame[frame.issue != issue]))
    days = [(day, mae_delta(group)) for day, group in frame.groupby(frame.index.date)]
    print("B wins", sum(delta < 0 for _, delta in days), "of", len(days))
    days.sort(key=lambda pair: pair[1])
    print("Best and worst", days[0], days[-1])
    for width in (3, 6):
        print(width, "hours", peak_errors(frame, width))


if __name__ == "__main__":
    main()
