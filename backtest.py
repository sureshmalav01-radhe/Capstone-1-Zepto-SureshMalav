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


if __name__ == "__main__":
    weekly = load_weekly()
    bt = run_backtest(weekly)
    bt.to_csv("outputs/backtest.csv", index=False)

    print("Rows:", len(bt))
    print(bt.groupby("origin").agg(
        rows=("sku_id", "size"), skus=("sku_id", "nunique"),
        first_week=("week_no", "min"), last_week=("week_no", "max"),
    ))
    print("Missing actuals:", int(bt["actual_units"].isna().sum()))
    print("Mean APE, model:", round(bt["ape_model"].mean(), 2))
    print("Mean APE, no-uplift:", round(bt["ape_no_uplift"].mean(), 2))