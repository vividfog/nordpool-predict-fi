"""F004a: frozen Swedish nuclear output. Future measurements are diagnostic only."""
import pandas as pd

from ..sources import energy


def frozen(nuclear, issue, history, future):
    limit = issue.normalize()
    known = nuclear.loc[nuclear.index < limit].dropna().sort_index()
    if known.empty or limit - known.index[-1] > pd.Timedelta(hours=3):
        raise ValueError("Missing or stale Swedish nuclear observation")
    level = known.iloc[-1]
    past = known.reindex(history).where(history < limit, level)
    return past.to_frame("SE_NuclearMW"), pd.DataFrame({"SE_NuclearMW": level}, index=future)


def f004a(issue, history, future, offline):
    return frozen(energy(offline).nuclear, issue, history, future)
