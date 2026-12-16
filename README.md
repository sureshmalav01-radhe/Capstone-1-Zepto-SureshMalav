# Capstone-1-Zepto-SureshMalav
## A3: Data-quality log

| # | Rule | Rows affected | Check that proves the fix |
|---|------|---------------|---------------------------|
| 1 | Drop exact duplicate rows | 50 | Rows 30,374 -> 30,324; the raw file had 50 duplicated rows |
| 2 | Strip spaces, uppercase sku_id | 2,143 | Distinct sku_id 96 -> 33; all sku_id values equal their stripped uppercase form |
| 3 | selling_price text -> whole number price_inr | 30,324 (6,167 "Rs.", 18,021 rupee symbol, 6,136 plain) | price_inr is an int64 column with no text left |
| 4 | units_sold > 1,000 set blank (entry error) | 12 | No units_sold above 1,000 remain (count = 0) |
| 5 | Other blank units_sold stay blank | 242 | Total blank = 254 (242 + 12); blanks were not filled with 0 |

Row counts: raw 30,374 -> after rule 1: 30,324 (unchanged by rules 2 to 5).
Distinct sku_id: 96 -> 96 (after rule 1) -> 33 (after rule 2).

### Blank units_sold: three questions
- **Do I need this column?** Yes. units_sold is the demand signal every forecast is built on.
- **What does a blank mean?** The sale was not recorded. It does not mean zero sales.
- **Would filling it invent information?** Yes. Filling it with 0 or an average would create sales that were never recorded. Blanks stay blank, and weekly_units uses the average of the non-blank days (R1).
## B2: Forecast at origin 144 (weeks 145 to 148)

Run: `python forecast.py` writes `outputs/forecast_next4w.csv` (120 rows = 30 SKUs x 4 weeks).

| week_no | week_start | festival_label | forecast_units | value_inr |
|---------|------------|----------------|----------------|-----------|
| 145 | 2025-10-06 | (none) | 17,604 | INR 6,908,891 |
| 146 | 2025-10-13 | Diwali run-up | 23,751 | INR 9,592,995 |
| 147 | 2025-10-20 | Diwali | 29,852 | INR 12,222,899 |
| 148 | 2025-10-27 | Post-Diwali | 16,501 | INR 6,245,979 |

Cluster total: 87,707 units, INR 34,970,763.
Cold-start SKUs left out (fewer than 4 non-festive weeks): SKU031, SKU032, SKU033.

## B3: Top 3 SKUs per category by 4-week INR value

Run: `python run_sql.py sql/02_rank_forecast.sql`

| category | rank | sku_id | sku_name | forecast_units | value_inr | share of category value (%) |
|----------|------|--------|----------|----------------|-----------|-----------------------------|
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 3,882 | INR 1,009,205 | 30.5 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 2,607 | INR 860,389 | 26.0 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 4,908 | INR 760,681 | 23.0 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 2,231 | INR 1,070,670 | 37.1 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 1,641 | INR 878,183 | 30.4 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 1,617 | INR 363,876 | 12.6 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1,812 | INR