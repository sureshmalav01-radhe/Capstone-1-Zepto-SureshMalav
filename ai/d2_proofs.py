import glob
import os
import sqlite3

import pandas as pd

con = sqlite3.connect(":memory:")
for f in glob.glob("data/*.csv") + glob.glob("outputs/*.csv"):
    pd.read_csv(f).to_sql(os.path.splitext(os.path.basename(f))[0], con, index=False)


def run(title, sql):
    """Run one SQL query and print its result under a title."""
    print("\n" + title)
    print(pd.read_sql_query(sql, con).to_string(index=False))


run("DRAFT on raw tables", open("ai/d2_draft_original.sql").read())

run("P1 exact duplicates in raw",
    "SELECT COUNT(*) AS raw_rows, "
    "(SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_daily_sales)) AS distinct_rows "
    "FROM raw_daily_sales")

run("P2 entry errors in raw",
    "SELECT COUNT(*) AS rows_above_1000, MAX(units_sold) AS max_units "
    "FROM raw_daily_sales WHERE units_sold > 1000")

run("P3 rows lost by the INNER JOIN to sku_master",
    "SELECT COUNT(*) AS raw_rows, "
    "SUM(CASE WHEN s.sku_id IS NULL THEN 1 ELSE 0 END) AS rows_lost_in_join "
    "FROM raw_daily_sales d LEFT JOIN sku_master s ON d.sku_id = s.sku_id")

run("P4 which weeks are festive (draft used week 95 and window 83-94)",
    "SELECT DISTINCT week_no, week_start, festival_label, is_festive_week "
    "FROM calendar WHERE week_no BETWEEN 83 AND 96 ORDER BY week_no")

run("P5 blank units_sold in raw (SUM silently ignores them)",
    "SELECT COUNT(*) AS blank_rows FROM raw_daily_sales WHERE units_sold IS NULL")

run("CORRECTED on weekly_demand", open("ai/d2_corrected.sql").read())