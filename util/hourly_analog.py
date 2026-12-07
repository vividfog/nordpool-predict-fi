"""Hour-specific finite Hilbert-space analogs; input databases are read-only.

Price units: c/kWh, unchanged from the source database. Each local Helsinki
hour and local-calendar forecast horizon is a separate neighborhood.
"""

from dataclasses import dataclass
from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd

TZ = "Europe/Helsinki"
ACTUAL = "Price_cpkWh"
BASE = "PricePredict_cpkWh"


def utc(value):
    return pd.to_datetime(value, utc=True)


def publication_time(timestamp):
    """Repo's publication convention: previous local date at 14:00.

    This is a fixed approximation, not an exchange publication-event feed.
    """
    local = utc(timestamp).tz_convert(TZ)
    day = pd.Timestamp(local.date()) - pd.Timedelta(days=1)
    return (day + pd.Timedelta(hours=14)).tz_localize(TZ).tz_convert("UTC")


def read_table(path, table):
    if table not in {
        "prediction",
        "archived_predictions",
        "prediction_runs",
        "actual_prices",
    }:
        raise ValueError("Unsupported input table")
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        return pd.read_sql_query(f'SELECT * FROM "{table}"', conn)


def prepare(frame):
    df = frame.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    local = df["timestamp"].dt.tz_convert(TZ)
    df["local_hour"] = local.dt.hour
    # Categorical weekday: no assumption that adjacent weekdays are similar.
    for day in range(7):
        df[f"weekday_{day}"] = (local.dt.dayofweek == day).astype(float)
    phase = 2 * np.pi * (local.dt.dayofyear - 1) / 365.2425
    df["season_sin"], df["season_cos"] = np.sin(phase), np.cos(phase)
    if "issued_at" in df:
        df["issued_at"] = pd.to_datetime(df["issued_at"], utc=True)
        issued = df["issued_at"].dt.tz_convert(TZ)
        df["horizon_days"] = [
            (target.date() - run.date()).days for target, run in zip(local, issued)
        ]
    return df


def load_dump(path):
    """Latest-state diagnostic only: this has no feature-vintage provenance."""
    df = prepare(read_table(path, "prediction"))
    df["provenance"] = "latest_state_diagnostic"
    return df


def load_archive(path, prediction_path=None):
    """Keep archived features intact; join ONLY actual prices from latest DB."""
    points = read_table(path, "archived_predictions")
    runs = read_table(path, "prediction_runs").rename(
        columns={"run_datetime": "issued_at"}
    )
    df = prepare(
        points.merge(runs[["run_id", "issued_at"]], on="run_id", validate="many_to_one")
    )
    # actual_prices is authoritative; legacy archives can lack this table.
    try:
        actuals = read_table(path, "actual_prices")
    except (sqlite3.OperationalError, pd.errors.DatabaseError):
        actuals = pd.DataFrame(columns=["timestamp", ACTUAL])
    if prediction_path is not None:
        latest = read_table(prediction_path, "prediction")
        actuals = (
            latest[["timestamp", ACTUAL]].copy()
            if actuals.empty
            else pd.concat(
                [actuals[["timestamp", ACTUAL]], latest[["timestamp", ACTUAL]]]
            )
        )
    if not actuals.empty:
        actuals["timestamp"] = pd.to_datetime(actuals["timestamp"], utc=True)
        actuals = actuals.dropna(subset=[ACTUAL]).drop_duplicates(
            "timestamp", keep="last"
        )
        mapped = df["timestamp"].map(actuals.set_index("timestamp")[ACTUAL])
        df[ACTUAL] = mapped.combine_first(df[ACTUAL])
    # Archived actuals may have been backfilled: exclude post-publication runs
    # by timestamp rather than trusting whether the price column is null.
    pubs = df["timestamp"].map(publication_time)
    df = df.loc[(df["issued_at"] < pubs) & (df["horizon_days"] >= 1)].copy()
    df["provenance"] = "archived_forecast"
    return df.sort_values(["issued_at", "timestamp"]).reset_index(drop=True)


def feature_groups(columns):
    """Group-balanced geometry prevents station count dominating distance."""
    groups = {
        "nuclear": ["NuclearPowerMW"],
        "wind_power": ["WindPowerMW"],
        "imports": ["SE1_FI", "SE3_FI", "EE_FI"],
        "temperature": sorted(c for c in columns if c.startswith("t_")),
        "wind_speed": sorted(c for c in columns if c.startswith("ws_")),
        "european_wind": sorted(c for c in columns if c.startswith("eu_ws_")),
        "solar": ["mean_irradiance", "std_irradiance"],
        "hydrology": sorted(c for c in columns if c.startswith("Hydro")),
        "weekday": [f"weekday_{i}" for i in range(7)],
        "holiday": ["holiday"],
        "season": ["season_sin", "season_cos"],
    }
    if not any(c in columns for c in groups["imports"]):
        groups["imports"] = ["ImportCapacityMW"]
    return {
        g: [c for c in cols if c in columns]
        for g, cols in groups.items()
        if any(c in columns for c in cols)
    }


def weighted_quantile(values, weights, quantiles):
    values, weights = np.asarray(values, float), np.asarray(weights, float)
    order = np.argsort(values, kind="stable")
    values, weights = values[order], weights[order]
    return np.interp(
        quantiles, (np.cumsum(weights) - weights / 2) / weights.sum(), values
    )


@dataclass(frozen=True)
class AnalogConfig:
    neighbors: int = 40
    min_neighbors: int = 15
    max_missing: float = 0.4
    lower: float = 0.1
    upper: float = 0.9

    def __post_init__(self):
        if not 1 <= self.min_neighbors <= self.neighbors:
            raise ValueError("Require 1 <= min_neighbors <= neighbors")
        if not 0 <= self.max_missing < 1 or not 0 < self.lower < 0.5 < self.upper < 1:
            raise ValueError("Invalid missing fraction or quantiles")


class HourlyAnalogEngine:
    def __init__(self, history, config=None):
        self.history = history.copy()
        self.config = config or AnalogConfig()

    def predict(self, query, as_of, *, residual=True):
        """Fit geometry on eligible past points, then return explicit neighbors.

        No future scaling, price labels, or duplicate forecast runs enter the fit.
        Only delivered hours (target + 1h <= as_of) are used as outcomes, a deliberately
        conservative availability rule. No formal coverage guarantee is asserted.
        """
        cfg, as_of = self.config, utc(as_of)
        q = query.copy()
        target = utc(q["timestamp"])
        hour = target.tz_convert(TZ).hour
        hist = self.history
        mask = (
            (hist["local_hour"] == hour)
            & (hist["timestamp"] + pd.Timedelta(hours=1) <= as_of)
            & hist[ACTUAL].notna()
        )
        if residual:
            if as_of >= publication_time(target):
                raise ValueError("Target price was already published at as_of")
            if "issued_at" in q and utc(q["issued_at"]) != as_of:
                raise ValueError("Query feature vintage must equal as_of")
            if "issued_at" not in hist or "horizon_days" not in q:
                raise ValueError(
                    "Residual mode requires archived feature vintages and horizon_days"
                )
            mask &= (
                (hist["issued_at"] < as_of)
                & (hist["horizon_days"] == int(q["horizon_days"]))
                & hist[BASE].notna()
            )
            if (
                "provenance" not in hist
                or not hist.loc[mask, "provenance"].eq("archived_forecast").all()
            ):
                raise ValueError("Residual mode requires archived_forecast provenance")
        past = hist.loc[mask].copy()
        # One delivery hour per date: repeated runs are not independent samples.
        sort_cols = ["issued_at"] if "issued_at" in past else ["timestamp"]
        past = past.sort_values(sort_cols).drop_duplicates("timestamp", keep="last")
        # Repeated DST hour is a distinct UTC delivery period, same local group.
        base = float(q[BASE]) if pd.notna(q.get(BASE)) else None
        result = dict(
            timestamp=target.isoformat(),
            as_of=as_of.isoformat(),
            local_hour=hour,
            horizon_days=int(q["horizon_days"]) if "horizon_days" in q else None,
            mode="archived_residual" if residual else "latest_state_diagnostic",
            baseline=base,
            prediction=base,
            lower=None,
            upper=None,
            interval_calibrated=False,
            candidate_count=len(past),
            neighbors=[],
            status="insufficient_history",
        )
        if residual and base is None:
            result["status"] = "missing_baseline"
            return result
        if len(past) < cfg.min_neighbors:
            return result
        groups = feature_groups(past.columns)
        columns, weights, group_names = [], [], []
        for group, cols in groups.items():
            # Select using historical availability, never target outcome.
            cols = [c for c in cols if past[c].notna().mean() >= 1 - cfg.max_missing]
            for col in cols:
                columns.append(col)
                weights.append(1 / len(cols))
                group_names.append(group)
        physical = [
            g for g in set(group_names) if g not in {"weekday", "holiday", "season"}
        ]
        if not physical:
            result["status"] = "missing_physical_features"
            return result
        x = (
            past[columns]
            .apply(pd.to_numeric, errors="coerce")
            .replace([np.inf, -np.inf], np.nan)
        )
        v = pd.to_numeric(q.reindex(columns), errors="coerce").replace(
            [np.inf, -np.inf], np.nan
        )
        missing = float(v.isna().mean())
        result.update(features=columns, query_missing_fraction=missing)
        if missing > cfg.max_missing:
            result["status"] = "missing_query_features"
            return result
        # All scales and imputations are computed on the past, per local hour.
        med = x.median()
        scale = (x.quantile(0.75) - x.quantile(0.25)).replace(0, np.nan)
        scale = scale.fillna(x.std().replace(0, np.nan)).fillna(1.0)
        w = np.asarray(weights) / sum(weights)
        delta = (x.fillna(med) - v.fillna(med)) / scale
        missing_delta = x.isna().to_numpy(float) - v.isna().to_numpy(float)
        distance = np.sqrt(
            (delta.to_numpy() ** 2 * w).sum(axis=1) + (missing_delta**2 * w).sum(axis=1)
        )
        eligible = x.isna().mean(axis=1).to_numpy() <= cfg.max_missing
        ids = np.flatnonzero(eligible)
        ids = ids[np.argsort(distance[ids], kind="stable")[: cfg.neighbors]]
        if len(ids) < cfg.min_neighbors:
            result["status"] = "insufficient_complete_neighbors"
            return result
        near = past.iloc[ids]
        d = distance[ids]
        bandwidth = max(float(np.median(d)), 1e-6)
        nw = np.exp(-0.5 * (d / bandwidth) ** 2)
        nw /= nw.sum()
        values = near[ACTUAL].to_numpy(float)
        price_q = weighted_quantile(values, nw, [cfg.lower, 0.5, cfg.upper])
        if residual and base is not None:
            errors = values - near[BASE].to_numpy(float)
            quantiles = weighted_quantile(errors, nw, [cfg.lower, 0.5, cfg.upper])
            lo, pred, hi = base + quantiles
            result["bias_correction"] = float(quantiles[1])
        else:
            lo, pred, hi = price_q
        contributions = (delta.iloc[ids].to_numpy() ** 2 + missing_delta[ids] ** 2) * w
        neighbors = []
        for j, (_, row) in enumerate(near.iterrows()):
            item = dict(
                timestamp=row["timestamp"].isoformat(),
                distance=float(d[j]),
                weight=float(nw[j]),
                actual=float(row[ACTUAL]),
                group_distance_squared={
                    g: float(contributions[j, np.array(group_names) == g].sum())
                    for g in sorted(set(group_names))
                },
            )
            if "issued_at" in row:
                item["issued_at"] = row["issued_at"].isoformat()
            if residual:
                item["baseline"] = float(row[BASE])
                item["error"] = float(row[ACTUAL] - row[BASE])
            neighbors.append(item)
        result.update(
            status="ok",
            prediction=float(pred),
            lower=float(lo),
            upper=float(hi),
            analog_price_quantiles=price_q.tolist(),
            neighbors=neighbors,
            effective_neighbors=float(1 / np.sum(nw**2)),
            nearest_distance=float(d.min()),
            farthest_distance=float(d.max()),
            support_warning="Empirical neighborhood; coverage and support require replay validation.",
        )
        return result


def replay(history, *, start, end, residual=True, config=None):
    """Chronological out-of-sample replay, with one query per target/horizon.

    For archived runs the latest run before publication is picked within each
    calendar horizon. As-of cutoff and geometry remain specific to that run.
    Latest-state mode is explicitly an oracle-feature diagnostic, not forecast skill.
    """
    df = history.copy()
    if residual:
        df = df.sort_values("issued_at").drop_duplicates(
            ["timestamp", "horizon_days"], keep="last"
        )
    queries = df.loc[df["timestamp"].between(utc(start), utc(end)) & df[ACTUAL].notna()]
    engine = HourlyAnalogEngine(history, config)
    rows = []
    for _, q in queries.sort_values("timestamp").iterrows():
        as_of = q["issued_at"] if residual else q["timestamp"] - pd.Timedelta(days=1)
        result = engine.predict(q, as_of, residual=residual)
        result.pop("neighbors", None)
        result.pop("features", None)
        result["actual"] = float(q[ACTUAL])
        rows.append(result)
    return (
        pd.DataFrame(rows)
        if rows
        else pd.DataFrame(
            columns=[
                "local_hour",
                "horizon_days",
                "status",
                "actual",
                "prediction",
                "mode",
            ]
        )
    )


def metrics(replayed):
    if replayed.empty:
        return {"queries": 0, "predicted": 0}
    good = replayed.loc[replayed["status"] == "ok"]
    result = {"queries": len(replayed), "predicted": len(good)}
    if good.empty:
        return result
    actual = good["actual"]
    result.update(
        mae_cpkWh=float((good["prediction"] - actual).abs().mean()),
        empirical_interval_coverage=float(
            ((actual >= good["lower"]) & (actual <= good["upper"])).mean()
        ),
        mean_interval_width_cpkWh=float((good["upper"] - good["lower"]).mean()),
        above_upper_fraction=float((actual > good["upper"]).mean()),
        below_lower_fraction=float((actual < good["lower"]).mean()),
    )
    if good["mode"].eq("archived_residual").all():
        result["baseline_mae_cpkWh"] = float((good["baseline"] - actual).abs().mean())
    return result


class OnlineLedger:
    """Append-only forecast receipts plus updatable outcomes in a separate DB.

    Replaying the same issue/target/horizon is idempotent. Settling outcomes never
    changes saved forecasts. Query records carry their full neighbor provenance.
    """

    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS forecasts (
                issued_at TEXT NOT NULL, target TEXT NOT NULL, horizon INTEGER NOT NULL,
                payload TEXT NOT NULL, actual REAL,
                PRIMARY KEY (issued_at, target, horizon))""")

    def record(self, results):
        import json

        with sqlite3.connect(self.path) as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO forecasts VALUES (?, ?, ?, ?, NULL)",
                [
                    (
                        r["as_of"],
                        r["timestamp"],
                        r["horizon_days"] if r["horizon_days"] is not None else -1,
                        json.dumps(r, ensure_ascii=False, allow_nan=False),
                    )
                    for r in results
                ],
            )

    def settle(self, actuals, as_of):
        as_of = utc(as_of)
        actuals = actuals.loc[
            (actuals["timestamp"] + pd.Timedelta(hours=1) <= as_of)
            & actuals[ACTUAL].notna()
        ]
        with sqlite3.connect(self.path) as conn:
            conn.executemany(
                "UPDATE forecasts SET actual=? WHERE target=?",
                [
                    (float(r[ACTUAL]), r["timestamp"].isoformat())
                    for _, r in actuals.iterrows()
                ],
            )

    def evaluate(self):
        import json

        with sqlite3.connect(self.path) as conn:
            receipts = conn.execute(
                "SELECT payload, actual FROM forecasts WHERE actual IS NOT NULL"
            ).fetchall()
        rows = [
            dict(json.loads(payload), actual=actual) for payload, actual in receipts
        ]
        # Report each forecast horizon separately; no global coverage shortcut.
        out = {}
        if rows:
            df = pd.DataFrame(rows)
            local = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert(TZ)
            df["local_hour"] = local.dt.hour
            for key, group in df.groupby(
                ["mode", "horizon_days", "local_hour"], dropna=False
            ):
                out["/".join(map(str, key))] = metrics(group)
        return out
