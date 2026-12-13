"""F002: append only the six raw Swedish 2 m temperatures in degrees Celsius."""
import pandas as pd

from ..sources import weather

NAMES = ["SE_T2M_" + site for site in
         ("Markbygden", "Blakliden", "Hajsberget", "Stockholm", "Malmo", "Goteborg")]


def temperatures(frame, index):
    values = frame.loc[index, [f"t{i}" for i in range(len(NAMES))]].copy()
    values.columns = NAMES
    if values.isna().any().any():
        raise ValueError("Missing Swedish temperature, check forecast vintage and coverage")
    return values


def build(issue, history, future, offline, forecast):
    # Short-range archive is safe only for historical hours before this run.
    # Known Finnish prices can include hours later on the day of issue.
    archive = weather(0, offline)
    run = forecast(issue, offline)
    boundary = issue.normalize() - pd.Timedelta(hours=6)
    past = pd.concat([temperatures(archive, history[history < boundary]),
                      temperatures(run, history[history >= boundary])])
    return past.reindex(history), temperatures(run, future)
