"""Offline CLI for hour-specific historical analogs. No external API calls."""

import argparse
import json
from pathlib import Path
import sqlite3
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from util.hourly_analog import (
    AnalogConfig,
    HourlyAnalogEngine,
    OnlineLedger,
    load_archive,
    load_dump,
    metrics,
    prepare,
    publication_time,
    replay,
    utc,
)


def restore(dump, output):
    """Restore trusted repo SQL, accommodating its orphan sqlite_sequence delete."""
    if Path(output).exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    sql = Path(dump).read_text().replace("DELETE FROM sqlite_sequence;", "")
    with sqlite3.connect(output) as conn:
        conn.executescript(sql)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=["restore", "inspect", "query", "forecast", "backtest", "settle"],
    )
    parser.add_argument("--prediction-db", default="data/prediction.db")
    parser.add_argument("--archive-db")
    parser.add_argument("--dump", default="data/dump.sql")
    parser.add_argument("--target", help="Timezone-aware target timestamp")
    parser.add_argument("--as-of", help="Timezone-aware issue/cutoff timestamp")
    parser.add_argument(
        "--query-csv",
        help="Feature snapshot with timestamp column; not latest-state DB features",
    )
    parser.add_argument(
        "--diagnostic",
        action="store_true",
        help="Explicitly allow latest-state/oracle-feature diagnostics",
    )
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--neighbors", type=int, default=40)
    parser.add_argument("--ledger", default="data/hourly_analog_ledger.db")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.action == "restore":
        restore(args.dump, args.prediction_db)
        return
    if args.action == "settle":
        if not args.as_of:
            parser.error("settle requires --as-of")
        ledger = OnlineLedger(args.ledger)
        ledger.settle(load_dump(args.prediction_db), args.as_of)
        result = ledger.evaluate()
    else:
        if not args.archive_db and not args.diagnostic:
            parser.error(
                "Provide --archive-db for real forecasts, or --diagnostic for latest-state exploration"
            )
        history = (
            load_archive(args.archive_db, args.prediction_db)
            if args.archive_db
            else load_dump(args.prediction_db)
        )
        residual = bool(args.archive_db)
        config = AnalogConfig(neighbors=args.neighbors)
        if args.action == "inspect":
            result = dict(
                rows=len(history),
                mode="archived_forecast" if residual else "latest_state_diagnostic",
                start=str(history["timestamp"].min()),
                end=str(history["timestamp"].max()),
                hours=history.groupby("local_hour").size().to_dict(),
                columns=list(history.columns),
            )
        elif args.action == "backtest":
            if not args.start or not args.end:
                parser.error("backtest requires --start and --end")
            output = replay(
                history,
                start=args.start,
                end=args.end,
                residual=residual,
                config=config,
            )
            result = dict(
                mode="archived_residual" if residual else "oracle_feature_diagnostic",
                overall=metrics(output),
                by_hour={str(h): metrics(g) for h, g in output.groupby("local_hour")},
                by_horizon={
                    str(h): metrics(g)
                    for h, g in output.groupby("horizon_days", dropna=False)
                },
            )
            if args.output:
                Path(args.output).parent.mkdir(parents=True, exist_ok=True)
                output.to_csv(Path(args.output).with_suffix(".csv"), index=False)
        else:
            if not args.as_of or (args.action == "query" and not args.target):
                parser.error(
                    "query requires --target and --as-of; forecast requires --as-of"
                )
            if residual:
                if args.query_csv:
                    query_frame = pd.read_csv(args.query_csv)
                    query_frame["issued_at"] = args.as_of
                    query_frame = prepare(query_frame)
                else:
                    query_frame = history.loc[history["issued_at"] == utc(args.as_of)]
                    if query_frame.empty:
                        parser.error(
                            "No archived run at --as-of; provide --query-csv with the actual feature snapshot"
                        )
            else:
                query_frame = history
            if args.action == "query":
                selected = query_frame.loc[query_frame["timestamp"] == utc(args.target)]
                if len(selected) != 1:
                    parser.error("Expected exactly one target row in query snapshot")
            else:
                as_of = utc(args.as_of)
                selected = query_frame.loc[
                    (query_frame["timestamp"] > as_of)
                    & (query_frame["timestamp"] <= as_of + pd.Timedelta(days=7))
                ]
                if residual:
                    selected = selected.loc[
                        selected["timestamp"].map(publication_time) > as_of
                    ]
                if selected.empty:
                    parser.error("No future unknown-price targets in snapshot")
            engine = HourlyAnalogEngine(history, config)
            results = [
                engine.predict(q, args.as_of, residual=residual)
                for _, q in selected.sort_values("timestamp").iterrows()
            ]
            OnlineLedger(args.ledger).record(results)
            result = results[0] if args.action == "query" else results
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(
            json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        )
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
