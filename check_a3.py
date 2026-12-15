import pandas as pd

raw = pd.read_csv("data/raw_daily_sales.csv")
print("Rule 1: exact duplicate rows:", raw.duplicated().sum())

d = raw.drop_duplicates()
print("Rule 2: sku_id rows needing fix:", (d.sku_id != d.sku_id.str.strip().str.upper()).sum())

p = d.selling_price.astype(str)
print("Rule 3: prices with 'Rs.':", p.str.startswith("Rs.").sum())
print("Rule 3: prices with rupee symbol:", p.str.startswith("\u20b9").sum())
print("Rule 3: plain number prices:", p.str.fullmatch(r"\d+").sum())

c = pd.read_csv("data/clean_daily_sales.csv")
print("After clean: units_sold > 1000:", (c.units_sold > 1000).sum())
print("After clean: blank units_sold:", c.units_sold.isna().sum())
print("After clean: distinct sku_id:", c.sku_id.nunique())
print("After clean: sku_id all upper and stripped:", (c.sku_id == c.sku_id.str.strip().str.upper()).all())
print("After clean: price_inr dtype:", c.price_inr.dtype)