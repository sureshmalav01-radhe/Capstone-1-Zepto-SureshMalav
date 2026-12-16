import numpy as np
import pandas as pd

from backtest import ape
from forecast import (HORIZON, MIN_WEEKS, baseline_stats, festive_multipliers,
                      load_week_calendar, load_weekly)

ORIGIN = 144


def cold_start_skus(weekly, origin):
    """Return (sku_id, own baseline, n_weeks) for SKUs that have 1 to 3
    non-festive weeks in the 12 weeks up to the origin (they fail R2's 4-week rule)."""
    found = []
    for sku_id in sorted(weekly["sku_id"].unique()):
        mean, n = baseline_stats(weekly, sku_id, origin + 1)
        if 0 < n < MIN_WEEKS:
            found.append((sku_id, mean, n))
    return found


if __name__ == "__main__":
    weekly = load_weekly()
    weekly = weekly[weekly["week_no"] <= ORIGIN]
    mult = festive_multipliers(ORIGIN, weekly)
    lookup = {(m.category, m.festival_label): m.multiplier for m in mult.itertuples()}
    cal = load_week_calendar()
    weeks = cal[cal["week_no"].between(ORIGIN + 1, ORIGIN + HORIZON)]
    category = weekly.groupby("sku_id")["category"].first()
    price = weekly.groupby("sku_id")["price_inr"].first()
    cold = cold_start_skus(weekly, ORIGIN)

    # (b) forecast for weeks 145 to 148
    rows = []
    for sku_id, base, n in cold:
        for w in weeks.itertuples():
            label = w.festival_label
            m = 1.0 if pd.isna(label) else lookup[(category[sku_id], label)]
            units = base * m
            rows.append({
                "sku_id": sku_id, "week_no": w.week_no, "festival_label": label,
                "n_weeks": n, "baseline_units": base, "multiplier": m,
                "forecast_units": units, "price_inr": price[sku_id],
                "value_inr": units * price[sku_id],
            })
    out = pd.DataFrame(rows)
    out.to_csv("outputs/forecast_cold_start.csv", index=False)
    print("Rows:", len(out))
    print(out.round(2).to_string(index=False))
    print("Cold-start INR total:", round(out["value_inr"].sum()))
    print("Cold-start units total:", round(out["forecast_units"].sum()))

    # (c) reality check on Navratri weeks 143 and 144
    print("\nReality check (own baseline x category Navratri multiplier):")
    checks = []
    for sku_id, base, n in cold:
        m = lookup[(category[sku_id], "Navratri")]
        for wk in (143, 144):
            actual = weekly[(weekly["sku_id"] == sku_id) & (weekly["week_no"] == wk)][
                "weekly_units"].iloc[0]
            pred = base * m
            checks.append({"sku_id": sku_id, "week_no": wk, "baseline": base,
                           "navratri_multiplier": m, "predicted": pred,
                           "actual": actual, "ape_pct": ape(actual, pred)})
    checks = pd.DataFrame(checks)
    print(checks.round(2).to_string(index=False))
    print("Mean ape (%):", round(checks["ape_pct"].mean(), 2))

    # (d) interval: baseline +/- 1.96 x (SD / sqrt(n)), sample SD (n - 1)
    print("\nBaseline interval:")
    for sku_id, base, n in cold:
        vals = weekly[
            (weekly["sku_id"] == sku_id) & weekly["week_no"].between(133, 144)
            & (weekly["is_festive_week"] == 0)
        ]["weekly_units"].dropna()
        sd = vals.std()  # pandas uses n - 1
        half = 1.96 * sd / np.sqrt(len(vals))
        print(sku_id, "n =", len(vals), "| baseline", round(base, 1), "| SD", round(sd, 2),
              "| interval", round(base - half, 1), "to", round(base + half, 1))