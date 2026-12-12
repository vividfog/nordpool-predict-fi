"""Public inputs for F001. Only fixed public URLs enter the local cache."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

CACHE = Path(__file__).resolve().parents[1] / ".cache"
POINTS = "latitude=65.25,64.5,59.78,59.33,55.6,57.7&longitude=21.6,17,13,18.07,13,12"


def fetch(url, offline=False):
    key = hashlib.sha256(url.encode()).hexdigest()
    path = CACHE / (key + ".json")
    if not path.exists():
        if offline:
            raise FileNotFoundError(f"Missing cache entry {key}")
        with urlopen(url, timeout=100) as response:
            payload = json.load(response)
        CACHE.mkdir(exist_ok=True)
        record = dict(url=url, collected_at=datetime.now(timezone.utc).isoformat(),
                      payload=payload)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(record), encoding="utf-8")
        tmp.replace(path)
        return payload
    return json.loads(path.read_text(encoding="utf-8"))["payload"]


def energy(offline=False):
    data = fetch("https://api.energy-charts.info/v2/public_power?country=se"
                 "&start=2023-01-01&end=2026-12-11", offline)["data"]
    index = pd.to_datetime([row["timestamp"] for row in data], utc=True)
    df = pd.DataFrame([row["values"] for row in data], index=index)
    return df[["load", "wind_onshore", "nuclear"]].resample("h").mean()


def weather(days, offline=False):
    if days not in (0, 1, 7):
        raise ValueError(days)
    host = "previous-runs-api" if days else "historical-forecast-api"
    suffix = f"_previous_day{days}" if days else ""
    start = "2026" if days else "2023"
    url = (f"https://{host}.open-meteo.com/v1/forecast?{POINTS}"
           f"&hourly=temperature_2m{suffix},wind_speed_100m{suffix}"
           f"&start_date={start}-01-01&end_date=2026-12-11"
           "&models=gfs_global&wind_speed_unit=ms")
    data = fetch(url, offline)
    if len(data) != 6:
        raise ValueError("Expected six weather points")
    frames = []
    for i, point in enumerate(data):
        hourly = point["hourly"]
        index = pd.to_datetime(hourly["time"], utc=True)
        frames.append(pd.DataFrame({f"t{i}": hourly["temperature_2m" + suffix],
                                    f"w{i}": hourly["wind_speed_100m" + suffix]}, index=index))
    return pd.concat(frames, axis=1).sort_index()


if __name__ == "__main__":
    print(energy().count(), flush=True)
    for lead in (0, 1, 7):
        print(lead, weather(lead).dropna().shape, flush=True)
