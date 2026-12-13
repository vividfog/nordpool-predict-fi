"""Post-hoc sensitivity only. No target prices are read."""
from .cloud import frames, groups, rank


def check():
    h, q, p, w = frames("2026-12-10", True)
    variants = {"full": [], "base": sum(groups()[-3:], []),
                "no_se_wind": groups()[-2], "no_calendar": groups()[9]}
    for day, omit in [("2026-12-12", "2026-11-21"), ("2026-12-13", "2026-11-24")]:
        evening = q.loc[day].iloc[18:]
        for name, drop in variants.items():
            weights = w.copy()
            weights.loc[drop] = 0
            ranks = [rank(h, a, p, weights, 0) for _, a in evening.iterrows()]
            print(day, name, [str(r.index[0].date()) for r in ranks],
                  sum(r.price.iloc[0] for r in ranks) / len(ranks))
            if name == "full":
                without = [r.loc[r.index.strftime("%Y-%m-%d") != omit] for r in ranks]
                print("omit", omit, [str(r.index[0].date()) for r in without],
                      sum(r.price.iloc[0] for r in without) / len(without))
    cols = ["WindPowerMW", "temp_mean", "NuclearPowerMW", "ImportCapacityMW", *groups()[-2]]
    for i in [43, 67]:
        a = q.iloc[i]
        r = rank(h, a, p, w, 0)
        print(a.name, a[cols].to_dict(), r.head(5).to_string())
    # Difference in squared distances to the two 19:00 analogues, Sat vs Sun.
    sat, sun = q.iloc[43], q.iloc[67]
    a, b = [h.loc[rank(h, query, p, w, 0).index[0]] for query in (sat, sun)]
    change = 2 * (sun - sat) * (b - a) * w**2
    print("Contributions towards Sunday analogue", change.sum())
    print(change.reindex(change.abs().nlargest(10).index).to_string())
    print([(g[0], change[g].sum()) for g in groups()])


if __name__ == "__main__":
    check()


def confidence(z):
    """Descriptive check, not a threshold selection for deployment."""
    for side in [True, False]:
        margin = z.s15 if side else -z.s15
        hit = (z.truth >= 15) == side
        disagree = (z.F002 >= 15) != side
        for split in [False, True]:
            mask = (margin > 0) & (disagree if split else True)
            if not mask.any():
                continue
            mid = margin[mask].median()
            for group in [mask & (margin <= mid), mask & (margin > mid)]:
                print("high", side, "disagreement only", split, "median", round(mid, 4),
                      "correct", hit[group].sum(), "of", group.sum(),
                      "days", len(set(z.index[group].date)),
                      "MAE nearest / F002", (z.loc[group, ["nearest", "F002"]]
                                            .sub(z.truth[group], axis=0).abs().mean().round(3).to_dict()))
