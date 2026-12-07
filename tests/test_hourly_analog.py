import json
import sqlite3

import numpy as np
import pandas as pd
import pytest

from util.hourly_analog import (
    ACTUAL,
    BASE,
    AnalogConfig,
    HourlyAnalogEngine,
    OnlineLedger,
    feature_groups,
    load_archive,
    metrics,
    prepare,
    publication_time,
    replay,
    utc,
)


def history(n=50):
    targets = pd.date_range("2026-01-01T17:00:00Z", periods=n, freq="D")
    df = prepare(
        pd.DataFrame(
            {
                "timestamp": targets,
                "issued_at": targets - pd.Timedelta(days=2),
                "NuclearPowerMW": np.linspace(3000, 4000, n),
                "WindPowerMW": np.linspace(1000, 2000, n),
                ACTUAL: np.arange(n) + 10.0,
                BASE: np.arange(n) + 8.0,
            }
        )
    )
    df["provenance"] = "archived_forecast"
    return df


def query():
    return history(61).iloc[-1].copy()


def test_exact_hour_horizon_and_no_future_labels():
    h, q = history(), query()
    other = h.copy()
    other["local_hour"] = 18
    other[ACTUAL] = 100000.0
    wrong_horizon = h.copy()
    wrong_horizon["horizon_days"] = 3
    wrong_horizon[ACTUAL] = 100000.0
    future = prepare(pd.DataFrame([q]))
    future[ACTUAL] = -100000.0
    engine = HourlyAnalogEngine(pd.concat([h, other, wrong_horizon, future]))
    r = engine.predict(q, q["issued_at"])
    assert r["status"] == "ok"
    assert r["candidate_count"] == len(h)
    assert r["bias_correction"] == pytest.approx(2.0)
    assert r["prediction"] == pytest.approx(q[BASE] + 2.0)
    assert all(
        utc(p["timestamp"]) + pd.Timedelta(hours=1) <= q["issued_at"]
        for p in r["neighbors"]
    )
    clean = HourlyAnalogEngine(h).predict(q, q["issued_at"])
    assert r["prediction"] == clean["prediction"]
    assert r["nearest_distance"] == clean["nearest_distance"]


def test_duplicate_forecast_runs_do_not_add_neighbors():
    h, q = history(), query()
    duplicate = h.copy()
    duplicate["issued_at"] += pd.Timedelta(hours=1)
    r = HourlyAnalogEngine(pd.concat([h, duplicate])).predict(q, q["issued_at"])
    assert r["candidate_count"] == len(h)
    assert len({n["timestamp"] for n in r["neighbors"]}) == len(r["neighbors"])


def test_cold_start_and_missing_features_abstain():
    q = query()
    r = HourlyAnalogEngine(history(3)).predict(q, q["issued_at"])
    assert r["status"] == "insufficient_history"
    assert r["lower"] is None
    q[["NuclearPowerMW", "WindPowerMW"]] = np.nan
    q[[f"weekday_{i}" for i in range(7)]] = np.nan
    r = HourlyAnalogEngine(history()).predict(q, q["issued_at"])
    assert r["status"] == "missing_query_features"


def test_residual_requires_forecast_provenance():
    h, q = history(), query()
    h["provenance"] = "latest_state_diagnostic"
    with pytest.raises(ValueError, match="provenance"):
        HourlyAnalogEngine(h).predict(q, q["issued_at"])


def test_prices_and_identifiers_never_enter_distance():
    groups = feature_groups(
        list(history().columns) + ["archive_id", "run_id", "PricePredict_cpkWh_scaled"]
    )
    flat = [c for cols in groups.values() for c in cols]
    assert ACTUAL not in flat and BASE not in flat
    assert "archive_id" not in flat and "run_id" not in flat
    q = query()
    first = HourlyAnalogEngine(history()).predict(q, q["issued_at"])
    q[ACTUAL], q[BASE] = 1e9, q[BASE] + 123.0
    second = HourlyAnalogEngine(history()).predict(q, q["issued_at"])
    assert first["neighbors"] == second["neighbors"]
    assert second["prediction"] - first["prediction"] == pytest.approx(123.0)


def test_helsinki_hours_dst_and_publication():
    df = prepare(
        pd.DataFrame({"timestamp": ["2026-10-25T00:00:00Z", "2026-10-25T01:00:00Z"]})
    )
    assert df["local_hour"].tolist() == [3, 3]
    assert publication_time("2026-07-01T16:00:00Z") == utc("2026-06-30T11:00:00Z")
    assert publication_time("2026-12-01T17:00:00Z") == utc("2026-11-30T12:00:00Z")


def test_archive_only_joins_actuals_not_latest_features(tmp_path):
    archive, latest = tmp_path / "archive.db", tmp_path / "prediction.db"
    with sqlite3.connect(archive) as conn:
        pd.DataFrame(
            {
                "run_id": [1, 2],
                "run_datetime": ["2026-01-01T08:00:00Z", "2026-01-03T08:00:00Z"],
            }
        ).to_sql("prediction_runs", conn, index=False)
        pd.DataFrame(
            {
                "run_id": [1, 2],
                "timestamp": ["2026-01-03T17:00:00Z"] * 2,
                BASE: [12.0, 13.0],
                ACTUAL: [np.nan, 99.0],
                "WindPowerMW": [1000.0, 1100.0],
            }
        ).to_sql("archived_predictions", conn, index=False)
    with sqlite3.connect(latest) as conn:
        pd.DataFrame(
            {
                "timestamp": ["2026-01-03T17:00:00Z"],
                ACTUAL: [42.0],
                "WindPowerMW": [9999.0],
            }
        ).to_sql("prediction", conn, index=False)
    h = load_archive(archive, latest)
    assert len(h) == 1  # Second run was after publication.
    assert h.iloc[0]["WindPowerMW"] == 1000.0
    assert h.iloc[0][ACTUAL] == 42.0
    assert h.iloc[0]["horizon_days"] == 2


def test_online_receipts_idempotent_and_settlement_preserves_prediction(tmp_path):
    q = query()
    r = HourlyAnalogEngine(history()).predict(q, q["issued_at"])
    ledger = OnlineLedger(tmp_path / "online.db")
    ledger.record([r, r])
    ledger.settle(prepare(pd.DataFrame([q])), q["issued_at"])
    assert ledger.evaluate() == {}
    ledger.settle(prepare(pd.DataFrame([q])), q["timestamp"] + pd.Timedelta(hours=1))
    groups = ledger.evaluate()
    assert len(groups) == 1
    assert next(iter(groups.values()))["queries"] == 1
    with sqlite3.connect(ledger.path) as conn:
        payload, actual = conn.execute(
            "select payload, actual from forecasts"
        ).fetchone()
    assert json.loads(payload)["prediction"] == r["prediction"]
    assert actual == q[ACTUAL]


def test_replay_future_values_cannot_change_earlier_predictions():
    h = history(75)
    start, end = "2026-02-20", "2026-02-24T23:00:00Z"
    before = replay(h, start=start, end=end)
    h.loc[h["timestamp"] > utc(end), ACTUAL] = 1e8
    h.loc[h["timestamp"] > utc(end), "WindPowerMW"] = 1e8
    after = replay(h, start=start, end=end)
    pd.testing.assert_series_equal(before["prediction"], after["prediction"])
    pd.testing.assert_series_equal(
        before["nearest_distance"], after["nearest_distance"]
    )
    assert metrics(before)["mae_cpkWh"] == pytest.approx(0.0)


def test_invalid_config():
    with pytest.raises(ValueError):
        AnalogConfig(neighbors=3)


def test_invalid_query_vintage_and_published_price_rejected():
    q = query()
    engine = HourlyAnalogEngine(history())
    with pytest.raises(ValueError, match="vintage"):
        engine.predict(q, q["issued_at"] - pd.Timedelta(hours=1))
    with pytest.raises(ValueError, match="already published"):
        engine.predict(q, q["timestamp"])


def test_empty_replay_is_reportable():
    output = replay(history(), start="2030-01-01", end="2030-01-02")
    assert output.empty
    assert metrics(output) == {"queries": 0, "predicted": 0}


def test_restore_dump_with_orphan_sequence_delete(tmp_path):
    from scripts.hourly_analog import restore

    dump, db = tmp_path / "dump.sql", tmp_path / "prediction.db"
    dump.write_text(
        "BEGIN TRANSACTION; CREATE TABLE prediction (timestamp TEXT);"
        "INSERT INTO prediction VALUES ('2026-01-01');"
        "DELETE FROM sqlite_sequence; COMMIT;"
    )
    restore(dump, db)
    with sqlite3.connect(db) as conn:
        assert conn.execute("select count(*) from prediction").fetchone()[0] == 1
    with pytest.raises(FileExistsError):
        restore(dump, db)
