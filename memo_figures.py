import pandas as pd

fc = pd.read_csv("outputs/forecast_next4w.csv")
cs = pd.read_csv("outputs/forecast_cold_start.csv")
names = pd.read_csv("data/sku_master.csv")[["sku_id", "sku_name", "category"]]

fc["lower_value_inr"] = fc["lower_units"] * fc["price_inr"]
fc["upper_value_inr"] = fc["upper_units"] * fc["price_inr"]

print("Rows in forecast_next4w.csv:", len(fc))
print("Cluster 4-week units: lower", round(fc["lower_units"].sum()),
      "| forecast", round(fc["forecast_units"].sum()),
      "| upper", round(fc["upper_units"].sum()))
print("Cluster 4-week INR: lower", round(fc["lower_value_inr"].sum()),
      "| forecast", round(fc["value_inr"].sum()),
      "| upper", round(fc["upper_value_inr"].sum()))

weekly = fc.groupby("week_no")[["forecast_units", "value_inr"]].sum().round(0)
print("\nBy week:\n", weekly)
peak = weekly["forecast_units"].idxmax()
print("Peak week:", peak,
      "| units vs week 145:", round(weekly.loc[peak, "forecast_units"] / weekly.loc[145, "forecast_units"], 2), "x")

top5 = (fc.groupby("sku_id")[["forecast_units", "value_inr"]].sum().reset_index()
        .merge(names, on="sku_id").sort_values("value_inr", ascending=False).head(5))
print("\nTop 5 SKUs by 4-week INR value:\n", top5.round(0).to_string(index=False))
print("Top 5 share of cluster INR (%):", round(top5["value_inr"].sum() / fc["value_inr"].sum() * 100, 1))

cat = (fc.merge(names[["sku_id", "category"]], on="sku_id")
       .groupby("category")[["forecast_units", "upper_units", "value_inr"]].sum().round(0))
print("\nBy category:\n", cat)

print("\nCold-start INR total (forecast_cold_start.csv):", round(cs["value_inr"].sum()))