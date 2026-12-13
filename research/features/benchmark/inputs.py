"""Frozen F001 forecast origins. Times are UTC, local dates are Finnish."""
from functools import partial
from urllib.request import urlopen

import pandas as pd

from ..F002 import temperature
from ..F004.nuclear import f004a
from ..F005 import demand
from ..F006 import combined
from ..sources import CACHE, POINTS, energy, fetch, weather
from ..run import design, fit

SNAPSHOTS = {
    "2026-11-05": "1220e3685ddc500bff1ee66ad3612b881ae09c40",
    "2026-11-12": "f88279c6880c8aeb0690ad0f7e4e0251f659ecb3",
    "2026-11-19": "5aab8dce750a46344033cbbf9d6f1746fb670aef",
    "2026-11-26": "50ed42bd22676100062571c5c48ed83bf643c461",
    "2026-12-03": "e058d7a0c3ae7a6e64c19aad8de5f63a49e96145",
    "2026-12-10": "425497c36468019390ba92e1f206bb873837cdcf",
}
END = pd.Timestamp("2026-12-13T22:00Z")


def snapshot(day, offline, *, versions=SNAPSHOTS):
    sha = versions[day]
    path = CACHE / (sha + ".csv")
    if not path.exists():
        if offline:
            raise FileNotFoundError(path)
        url = f"https://raw.githubusercontent.com/vividfog/nordpool-predict-fi/{sha}/data/dump.csv"
        CACHE.mkdir(exist_ok=True)
        with urlopen(url, timeout=120) as response:
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(response.read())
            tmp.replace(path)
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df.timestamp, utc=True)
    return df.set_index("timestamp", verify_integrity=True).sort_index()


def actuals(offline):
    url = ("https://sahkotin.fi/prices?vat&start=2026-11-05T22:00:00Z"
           "&end=2026-12-13T23:00:00Z")
    df = pd.DataFrame(fetch(url, offline)["prices"])
    df.index = pd.to_datetime(df.date, utc=True)
    return df.loc[df.index < END, "value"] / 10


def forecast(issue, offline):
    run = issue.normalize() - pd.Timedelta(hours=6)
    url = (f"https://single-runs-api.open-meteo.com/v1/forecast?{POINTS}"
           f"&hourly=temperature_2m,wind_speed_100m&run={run:%Y-%m-%d}T18:00"
           "&models=gfs_global&wind_speed_unit=ms&forecast_days=10")
    data = fetch(url, offline)
    if len(data) != 6:
        raise ValueError("Expected six GFS points")
    frames = []
    for i, point in enumerate(data):
        h = point["hourly"]
        frames.append(pd.DataFrame({f"t{i}": h["temperature_2m"], f"w{i}": h["wind_speed_100m"]},
                                   index=pd.to_datetime(h["time"], utc=True)))
    return pd.concat(frames, axis=1)


def f001(issue, history, future, offline):
    """Return added columns only. No price labels are passed to this function."""
    limit = issue.normalize() - pd.Timedelta(days=1)
    power = energy(offline)
    y = (power.load - power.wind_onshore).loc[lambda s: s.index < limit]
    archive = weather(0, offline).dropna()
    ix = archive.index.intersection(y.dropna().index)
    beta = fit(design(archive.loc[ix]), y.loc[ix].to_numpy())
    pred = design(forecast(issue, offline).loc[future]) @ beta
    name = "SE_LoadMinusWindMW"
    return y.reindex(history).to_frame(name), pd.DataFrame({name: pred}, index=future)


def f002(issue, history, future, offline):
    return temperature.build(issue, history, future, offline, forecast)


def f005(issue, history, future, offline):
    source = snapshot(issue.strftime("%Y-%m-%d"), offline)
    weather_only = source.filter(regex=r"^(t_[0-9]+|holiday)$")
    return demand.build(issue, history, future, weather_only, demand.load_mw(offline))


CANDIDATES = {"F001": f001, "F002": f002, "F004a": f004a, "F005": f005}
for variant in ("F006a", "F006b", "F006c"):
    CANDIDATES[variant] = partial(combined.build, variant=variant, temperature=f002, forecast=forecast)
