"""Generate Markdown result tables from local scores."""
import numpy as np
import pandas as pd

from .run import OUT, SPACES, bins


def table(df):
    print("| " + " | ".join(map(str, df.columns)) + " |")
    print("|" + "---|" * len(df.columns))
    for row in df.round(3).itertuples(index=False, name=None):
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def report(z):
    x = z.loc[z.issue != "2026-12-10"].copy()
    x["period"] = np.where(x.issue < "2026-11", "Loka", "Marras–joulu")
    x["margin"] = x.margin.replace(-np.inf, np.nan)
    print("## Kaikki 1 336 tuntia\n")
    g = x.groupby("model")
    a = g[["top1","top3","missing","flip","far"]].sum()
    a["rank"] = g["rank"].mean()
    a["margin"] = g.margin.median()
    a["spread"] = g.spread.median()
    a["error"] = g.error.mean()
    table(a.loc[list(SPACES)].reset_index())
    print("## Oikea luokka kolmen lähimmän joukossa\n")
    b = x.pivot(index="time", columns="model", values="top3")
    stats = x.groupby(["model","period"]).top3.sum().unstack()
    stats["gains"] = (b & ~b.A.to_numpy()[:,None]).sum()
    stats["losses"] = (~b & b.A.to_numpy()[:,None]).sum()
    weeks = x.groupby(["issue","model"]).top3.sum().unstack()
    stats["weeks"] = weeks.gt(weeks.A, axis=0).sum()
    table(stats.loc[list(SPACES)].reset_index())
    table(weeks[list(SPACES)].reset_index())
    print("## Hintaluokat\n")
    counts = x[x.model == "A"].groupby("bucket").size()
    hit = x.groupby(["bucket","model"]).top3.sum().unstack()
    hit = hit[list(SPACES)].reindex(range(-1,21), fill_value=0)
    hit.insert(0,"N",counts.reindex(hit.index,fill_value=0))
    table(hit.reset_index())
    print("## Kalliit tunnit\n")
    high = x[x.truth >= 15].groupby("model")
    c = high[["top1","top3","high"]].sum()
    c["false"] = x[x.truth < 15].groupby("model").high.sum()
    c["top3_25"] = x[x.truth >= 25].groupby("model").top3.sum()
    c["error"] = high.error.mean()
    table(c.loc[list(SPACES)].reset_index())
    print("## Haun laajennus\n")
    for model in ["A", "F006c"]:
        print(model, "\n")
        part = x[x.model == model]
        cat = pd.cut(part.expansion.fillna(np.inf), [0,1.25,1.5,2,np.inf])
        r = part.groupby(cat, observed=True)
        s = r[["top1","top3","flip","error"]].mean()
        s.insert(0,"N",r.size())
        table(s.reset_index())
    print("## Lisätarkistukset\n")
    base = x[x.model == "A"]
    hard = base[(base.d <= base.d.quantile(.25)) & base.far]
    print("Läheiset ristiriidat A:ssa", len(hard), "\n")
    table(x[x.time.isin(hard.time)].groupby("model").agg({"error":"mean","far":"sum"}).reset_index())
    for name in ["F006a", "F006c"]:
        part = x[x.model == name].copy()
        part["wide"] = part.expansion.fillna(np.inf) > 1.25
        part["predicted"] = bins(part.nearest)
        print(name, "ja puuttuvien viidensien havaintojen määrä", int(part["sparse"].sum()), "\n")
        for key in ["period", "predicted"]:
            table(part.groupby([key,"wide"]).error.agg(["size","mean"]).reset_index())
    print("## Erillinen viikonloppu klo 18–23\n")
    q = z[z.issue == "2026-12-10"].copy()
    t = pd.to_datetime(q.time,utc=True).dt.tz_convert("Europe/Helsinki")
    q["day"] = t.dt.day
    q = q[(q.day >= 12) & (t.dt.hour >= 18)]
    table(q.groupby(["day","model"])[["truth","nearest","error","top3"]].mean().reset_index())


if __name__ == "__main__":
    report(pd.read_csv(OUT / "scores.csv"))
