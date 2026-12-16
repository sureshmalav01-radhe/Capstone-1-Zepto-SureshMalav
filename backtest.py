import pandas as pd
from forecast import load_weekly, make_forecast

ORIGINS = [94, 113, 134]


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(weekly):
    """Run make_forecast at each origin and attach actual weekly_units, the
    no-uplift forecast (baseline alone) and ape for both. make_forecast only
    sees weeks up to its origin, so nothing after the origin is used."""
    parts = []
    for origin in ORIGINS:
        fc = make_forecast(origin, weekly)
        fc["origin"] = origin
        parts.append(fc)
    bt = pd.concat(parts, ignore_index=True)

    actual = weekly[["sku_id", "week_no", "weekly_units"]].rename(
        columns={"weekly_units": "actual_units"}
    )
    category = weekly[["sku_id", "category"]].drop_duplicates()
    bt = bt.merge(actual, on=["sku_id", "week_no"], how="left")
    bt = bt.merge(category, on="sku_id", how="left")

    bt["no_uplift_units"] = bt["baseline_units"]
    bt["ape_model"] = ape(bt["actual_units"], bt["forecast_units"])
    bt["ape_no_uplift"] = ape(bt["actual_units"], bt["no_uplift_units"])

    cols = ["origin", "sku_id", "category", "week_no", "week_start", "festival_label",
            "baseline_units", "multiplier", "forecast_units", "no_uplift_units",
            "actual_units", "ape_model", "ape_no_uplift"]
    return bt[cols]


def mape_tables(bt):
    """C2: mean ape overall, festive vs non-festive, and by category."""
    cols = ["ape_model", "ape_no_uplift"]
    bt = bt.copy()
    bt["week_type"] = bt["festival_label"].notna().map({True: "Festive", False: "Non-festive"})
    overall = bt[cols].mean().round(2).to_frame("MAPE_pct").T
    by_type = bt.groupby("week_type")[cols].mean().round(2)
    by_type["rows"] = bt.groupby("week_type").size()
    by_cat = bt.groupby("category")[cols].mean().round(2)
    return overall, by_type, by_cat


def accuracy_band(bt):
    """C3: relative error e = (actual - forecast) / forecast over all backtest
    rows, its mean (mu), sample standard deviation (s) and the band multipliers."""
    e = (bt["actual_units"] - bt["forecast_units"]) / bt["forecast_units"]
    mu, s = e.mean(), e.std()
    within_1s = ((e - mu).abs() <= 1 * s).mean() * 100
    within_2s = ((e - mu).abs() <= 2 * s).mean() * 100
    low_mult = 1 + mu - 1.96 * s
    high_mult = 1 + mu + 1.96 * s
    inside = (
        (bt["actual_units"] >= bt["forecast_units"] * low_mult)
        & (bt["actual_units"] <= bt["forecast_units"] * high_mult)
    ).mean() * 100
    return mu, s, within_1s, within_2s, low_mult, high_mult, inside


if __name__ == "__main__":
    weekly = load_weekly()
    bt = run_backtest(weekly)
    bt.to_csv("outputs/backtest.csv", index=False)
    print("Backtest rows:", len(bt))

    overall, by_type, by_cat = mape_tables(bt)
    print("\nC2 overall MAPE (%):\n", overall)
    print("\nC2 festive vs non-festive MAPE (%):\n", by_type)
    print("\nC2 MAPE by category (%):\n", by_cat)

    mu, s, w1, w2, low_mult, high_mult, inside = accuracy_band(bt)
    print("\nC3 mu:", round(mu, 4), "| s:", round(s, 4))
    print("C3 within mu +/- 1s:", round(w1, 1), "% (empirical rule: 68%)")
    print("C3 within mu +/- 2s:", round(w2, 1), "% (empirical rule: 95%)")
    print("C3 band multipliers: low", round(low_mult, 4), "| high", round(high_mult, 4))
    print("C3 actuals inside the band:", round(inside, 1), "%")

    fc = pd.read_csv("outputs/forecast_next4w.csv")
    fc["lower_units"] = fc["forecast_units"] * low_mult
    fc["upper_units"] = fc["forecast_units"] * high_mult
    fc.to_csv("outputs/forecast_next4w.csv", index=False)
    print("\nBand added to outputs/forecast_next4w.csv")
    print("Cluster 4-week units: lower", round(fc["lower_units"].sum()),
          "| forecast", round(fc["forecast_units"].sum()),
          "| upper", round(fc["upper_units"].sum()))