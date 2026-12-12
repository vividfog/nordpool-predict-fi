# Käyttö: python toisto.py data/prediction.db [--raw]
import sys
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

db = Path(sys.argv[1]).resolve(strict=True)
zone = "Europe/Helsinki"
target = pd.Timestamp("2026-11-10 19:00", tz=zone)
# Konservatiivinen raja: viimeinen sallittu päivä on 2.11.2026.
cut = min(target.normalize() - pd.DateOffset(days=7),
          target - pd.Timedelta(days=7))
def utc(t):
    return t.tz_convert("UTC").isoformat()

# Nimet hyväksytään nimenomaisesti. Uutta hintajohdannaista ei voi
# vahingossa päästää sokean kohderivin SELECT-lauseeseen.
stations = """101256 101267 101673 101846 101784 101661 101783 101464
101481 101785 101794 101660 101268 101485 101462 101061 101840
100932 100908 101786 101986 101237 101065 101570 101004 101118
101191 101537 101608""".split()
temps = ["t_" + s for s in stations]
winds = ["ws_" + s for s in stations]
foreign = ["eu_ws_" + s for s in "EE01 EE02 DK01 DK02 DE01 DE02 SE01 SE02 SE03".split()]
irr = [s + "_irradiance" for s in ["sum", "mean", "std", "min", "max"]]
hydro = ["HydroPrecip_5d_median", "HydroPrecip_5d_p10", "HydroSWE_median", "HydroSWE_p10"]
w, n, ic = "WindPowerMW", "NuclearPowerMW", "ImportCapacityMW"
groups = [temps, winds, foreign, irr, hydro, [ic, "SE1_FI", "SE3_FI", "EE_FI"],
          [w], [n], ["WindPowerCapacityMW"], ["holiday"]]
cols = [s for group in groups for s in group]
price = "Price_cpkWh"
with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as conn:
    schema = {r[1] for r in conn.execute("PRAGMA table_info(prediction)")}
    expected = set(cols) | {"timestamp", price, "PricePredict_cpkWh"}
    if schema != expected or len(set(cols)) != 84:
        raise ValueError(f"Tarkista muuttunut skeema: {sorted(schema ^ expected)}")
    fields = ", ".join(f'"{c}"' for c in ["timestamp", *cols])
    base = " FROM prediction WHERE "
    qf = pd.read_sql_query("SELECT " + fields + base + "timestamp = ?",
                           conn, params=(utc(target),))
    h = pd.read_sql_query("SELECT " + fields + ", Price_cpkWh" + base +
                          "timestamp < ? AND Price_cpkWh IS NOT NULL",
                          conn, params=(utc(cut),))
if len(qf) != 1:
    raise ValueError("Kohde ei ole yksikäsitteinen")
q = qf.iloc[0][cols].astype(float)
h.index = pd.DatetimeIndex(pd.to_datetime(h.pop("timestamp"), utc=True)).tz_convert(zone)
h = h[h.index.hour.isin({(target.hour + k) % 24 for k in [-1, 0, 1]})].sort_index().copy()
assert h.index.is_unique and (h.index < target - pd.Timedelta(days=7)).all()
assert h.index.max() < cut
x = h[cols].astype(float)
p = h[price]
print("Kohde, poissulkeva raja, havaintoja, päiviä:", target, cut, len(h), len(set(h.index.date)))
print("Kohteen puuttuvat:", q.index[q.isna()].tolist())
print("Hintapyyhkäisyn ulkopuolella (<0 ja >100):", int((p < 0).sum()), int((p > 100).sum()))

# Dokumentointia varten määritelty koko vektorin vertailu. Jokainen
# kymmenestä ryhmästä saa yhtä paljon painoa. Jokainen sarake säilyy.
scale = x.quantile(.75) - x.quantile(.25)
scale = scale.where(scale > 0, x.std()).fillna(1)
scale = scale.where(scale > 0, 1)
weight = pd.Series({c: 1 / (len(groups) * len(g)) for g in groups for c in g})
sq = ((x - q) / scale).pow(2).mul(weight)
missing = sq.isna().sum(axis=1)
d84 = np.sqrt(sq.sum(axis=1, min_count=len(cols)))
# Puuttuvat ulottuvuudet voivat vain kasvattaa neliöetäisyyttä.
lower_bound = np.sqrt(sq.sum(axis=1, min_count=1))

# Jäädytetyssä ajossa taso laskettiin saatavilla olleista asemista.
# RMS laskettiin niistä asemapareista, joissa kumpikin arvo oli tiedossa.
# Puuttuva kohdearvo vaatii erillisen päätöksen ennen tämän haun uusimista.
if q[temps].isna().any():
    raise ValueError("Kohteelta puuttuu lämpöasema. Tarkista vertailun määritelmä.")
level = x[temps].mean(axis=1)
qlevel = q[temps].mean()
spatial_diff = x[temps].sub(level, axis=0).sub(q[temps] - qlevel, axis=1)
shape = np.sqrt(spatial_diff.pow(2).mean(axis=1))
proxy = x[[w, n, ic]].sum(axis=1, min_count=3)
qproxy = q[[w, n, ic]].sum(min_count=3)
d4 = np.sqrt((shape / .75)**2 + ((level - qlevel) / 3)**2 +
             ((x[n] - q[n]) / 400)**2 + ((proxy - qproxy) / 800)**2)
def first(series):
    s = series.dropna()
    if s.empty:
        return "—"
    t = s.idxmin()
    row = x.loc[t]
    return (f"{t.isoformat()} d={s.loc[t]:.3f} p={p.loc[t]:.4f} "
            f"W={row[w]:.0f} N={row[n]:.0f} I={row[ic]:.0f}")

for lo in range(0, 100, 5):
    hi = lo + 5
    inside = (p >= lo) & ((p <= hi) if hi == 100 else (p < hi))
    ix = h.index[inside]
    print(lo, hi, "N", len(ix), "päivät", len(set(ix.date)),
          "klo täsmälleen", sum(ix.hour == target.hour),
          "D84", first(d84.loc[ix]), "D4", first(d4.loc[ix]),
          "vajaat", int((missing.loc[ix] > 0).sum()),
          "vajaiden D84-alaraja", first(lower_bound.loc[ix].where(missing.loc[ix] > 0)))

weekdays = h.index.dayofweek < 5
view = pd.DataFrame({"hinta": p, "lämpömuoto": shape, "D4": d4,
                     "D84": d84, "puuttuu": missing, w: x[w], n: x[n], ic: x[ic]})
print(view.loc[weekdays].nsmallest(10, "D4").to_string())
print("Täsmätunnin lähin ma–pe:", first(d4.loc[weekdays & (h.index.hour == target.hour)]))

# Kohdetta ja kilpailijoita verrataan suoraan sarake sarakkeelta.
if "--raw" in sys.argv:
    refs = ["2026-11-02 18:00", "2026-11-02 19:00", "2024-10-01 19:00",
            "2026-10-18 19:00", "2026-09-22 19:00", "2025-04-01 18:00",
            "2024-11-18 19:00", "2025-03-26 18:00"]
    raw = pd.DataFrame({"kohde": q})
    for stamp in refs:
        t = pd.Timestamp(stamp, tz=zone)
        if t not in x.index:
            continue
        old = x.loc[t]
        raw[stamp] = old
        raw["ero " + stamp] = q - old
    print(raw.to_string())
