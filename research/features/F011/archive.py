"""Read-only public archive definitions for F011."""
from ..benchmark.inputs import SNAPSHOTS, snapshot, forecast
from ..F007.october import ORIGINS
from ..benchmark.runner import ZONE
import pandas as pd

NEW = {
    "2026-08-06": "f114be983eb4e64cd93561984a068e2cf0193ff6",
    "2026-08-13": "cc300168f152dbe8e1efef39998a1c3f6f7fb7db",
    "2026-08-20": "a818a994b263b394dde57d50fd288379987de38f",
    "2026-08-27": "664825ad07e3530457b1d9b43195bbdd84b85304",
    "2026-09-03": "9f2e0a66e123ef77fc9ccf7b7348bd92877b81fe",
    "2026-09-10": "7d89788f63df5d2e0533c9f1702b247fc4fc8cf9",
    "2026-09-17": "47efe83a03eb2dc2a8483e1602d1187d0e11b3ef",
    "2026-09-24": "dd4134bd9f8da2865fef69da7dd68558768de201",
    "2026-10-22": "56e82008e7df46f24c6864f999af63c458cacf12",
    "2026-10-29": "f8803054fe1de5f1757a65144b9c8c90a8d21941",
}
VERSIONS = {**NEW, **ORIGINS, **SNAPSHOTS}
# 21 Oct 18Z GFS run unavailable. Do not substitute newer weather.
DAYS = [d for d in sorted(VERSIONS)[:-1] if d != "2026-10-22"]


def issue(day):
    return pd.Timestamp(day + " 06:00", tz=ZONE).tz_convert("UTC")


def prepare(day):
    snapshot(day, False, versions=VERSIONS)
    forecast(issue(day), False)


if __name__ == "__main__":
    for day in DAYS:
        prepare(day)
