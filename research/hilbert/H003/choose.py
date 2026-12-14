"""Organizer only. Never pass selection criteria to blinded evaluators."""
import hashlib

from ...features.F006.report import read
from ...features.sources import CACHE

EXCLUDED = {"11-26 19", "11-10 19", "11-16 12", "11-11 11", "11-19 14", "11-27 12"}


if __name__ == "__main__":
    z = read((CACHE / "F006").glob("*/*.csv"))
    pool = z[z.truth.between(30, 50) & (z.truth - z.stored >= 15)
             & (z.index.hour >= 7) & (z.index.hour <= 21) & (z.lead <= 7)
             & ~z.index.strftime("%m-%d %H").isin(EXCLUDED)]
    t = min(pool.index, key=lambda v: hashlib.sha256(("H003" + str(v)).encode()).hexdigest())
    print(t, pool.at[t, "issue"])
