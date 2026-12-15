import pandas as pd


def log(step, df):
    """Print row count and number of distinct sku_id after a cleaning rule."""
    print(f"{step}: rows={len(df)}, distinct sku_id={df['sku_id'].nunique()}")


df = pd.read_csv("data/raw_daily_sales.csv")
log("Raw", df)

# Rule 1: drop exact duplicate rows
df = df.drop_duplicates()
log("Rule 1 (drop duplicates)", df)

# Rule 2: strip spaces and uppercase sku_id
df["sku_id"] = df["sku_id"].str.strip().str.upper()
log("Rule 2 (clean sku_id)", df)

# Rule 3: selling_price text -> whole number price_inr
df["price_inr"] = (
    df["selling_price"].astype(str).str.replace(r"[^0-9]", "", regex=True).astype(int)
)
log("Rule 3 (price_inr)", df)

# Rule 4: units_sold above 1000 is an entry error -> blank
n_blanked = int((df["units_sold"] > 1000).sum())
df.loc[df["units_sold"] > 1000, "units_sold"] = float("nan")
log("Rule 4 (entry errors blanked)", df)
print("Values blanked by rule 4:", n_blanked)

# Rule 5: other blanks stay blank (not 0)
print("Total blank units_sold:", int(df["units_sold"].isna().sum()))

out = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
out.to_csv("data/clean_daily_sales.csv", index=False)
print("Saved data/clean_daily_sales.csv with", len(out), "rows")