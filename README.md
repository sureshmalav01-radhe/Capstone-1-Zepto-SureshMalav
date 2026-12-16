
# Capstone-1-Zepto-SureshMalav

## Run order

Run every command from the repository root. Needs Python 3 with pandas and NumPy (`pip install pandas numpy`).

| Step | Command | Writes |
|------|---------|--------|
| 1 | `python generate_data.py` | data/raw_daily_sales.csv, data/sku_master.csv, data/calendar.csv |
| 2 | `python clean_data.py` | data/clean_daily_sales.csv (A1) |
| 3 | `python check_a3.py` | prints the A3 proof numbers |
| 4 | `python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv` | data/weekly_demand.csv (A2) |
| 5 | `python forecast.py` | outputs/forecast_next4w.csv (B1, B2) |
| 6 | `python run_sql.py sql/02_rank_forecast.sql` | prints the B3 ranking table |
| 7 | `python backtest.py` | outputs/backtest.csv, adds lower_units and upper_units to forecast_next4w.csv (C1 to C3) |
| 8 | `python run_sql.py sql/03_cold_start.sql` | prints the SKUs with fewer than 4 non-festive weeks (E3a) |
| 9 | `python cold_start.py` | outputs/forecast_cold_start.csv (E3b to E3d) |
| 10 | `python memo_figures.py` | prints the figures used in docs/decision_memo.md (E1) |
| 11 | `python ai/d2_proofs.py` | prints the D2 proofs and the draft vs corrected uplift |

`backtest.py` must run after `forecast.py`, because `forecast.py` rewrites forecast_next4w.csv and the band columns are added afterwards.

## Script output

`python clean_data.py`
```
Raw: rows=30374, distinct sku_id=96
Rule 1 (drop duplicates): rows=30324, distinct sku_id=96
Rule 2 (clean sku_id): rows=30324, distinct sku_id=33
Rule 3 (price_inr): rows=30324, distinct sku_id=33
Rule 4 (entry errors blanked): rows=30324, distinct sku_id=33
Values blanked by rule 4: 12
Total blank units_sold: 254
Saved data/clean_daily_sales.csv with 30324 rows
```

`python forecast.py`
```
Rows: 120
Cluster total units: 87707
Cluster total INR: 34970763
Cold-start SKUs left out: ['SKU031', 'SKU032', 'SKU033']
```

`python backtest.py`
```
Backtest rows: 360
C3 mu: 0.0192 | s: 0.1115
C3 actuals inside the band: 96.7 %
Cluster 4-week units: lower 70225 | forecast 87707 | upper 108558
```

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
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1,812 | INR 1,938,768 | 24.5 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1,830 | INR 1,894,293 | 23.9 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1,749 | INR 1,609,152 | 20.3 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 6,054 | INR 1,119,986 | 36.6 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 3,287 | INR 591,581 | 19.4 |
| Snacks | 3 | SKU018 | Chakli 250g | 4,531 | INR 475,725 | 15.6 |
| Staples | 1 | SKU029 | Sugar 1kg | 5,475 | INR 3,449,487 | 28.4 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 3,447 | INR 2,982,038 | 24.6 |
| Staples | 3 | SKU030 | Ghee 500ml | 4,818 | INR 2,794,611 | 23.0 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 2,345 | INR 1,582,579 | 27.9 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 2,830 | INR 1,273,620 | 22.5 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1,520 | INR 1,254,076 | 22.1 |

## C1: Backtest

Run: `python backtest.py` (after `python forecast.py`). Origins 94, 113 and 134, forecast weeks 95-98, 114-117 and 135-138.
`outputs/backtest.csv` has 360 rows (3 origins x 30 SKUs x 4 weeks). `make_forecast` filters to `week_no <= origin`, so no origin uses data after itself.

## C2: Accuracy (MAPE, %)

**Overall**

| Forecast | MAPE (%) |
|----------|----------|
| Model (baseline x multiplier) | 8.81 |
| No-uplift (baseline only) | 16.22 |

The festive multiplier cuts the mean error from 16.22% to 8.81%, which is nearly half.

**Festive vs non-festive weeks**

| Week type | Rows | Model | No-uplift |
|-----------|------|-------|-----------|
| Festive | 150 | 10.39 | 28.17 |
| Non-festive | 210 | 7.69 | 7.69 |

All of the gain comes from festive weeks (28.17% down to 10.39%); in non-festive weeks the multiplier is 1, so both forecasts are identical.

**By category**

| Category | Model | No-uplift |
|----------|-------|-----------|
| Beverages | 7.93 | 11.05 |
| Diyas & Decor | 10.07 | 20.11 |
| Dry Fruits | 10.10 | 18.59 |
| Snacks | 8.70 | 16.27 |
| Staples | 8.17 | 9.21 |
| Sweets | 7.92 | 22.10 |

The model's error stays between 7.9% and 10.1% in every category; the gain is largest for Sweets (22.10 to 7.92) and Diyas & Decor (20.11 to 10.07) and smallest for Staples (9.21 to 8.17). Assumption: Staples gain least because their festive uplift is small.

## C3: Accuracy band

Relative error e = (actual - forecast) / forecast over the 360 backtest rows; s is the sample standard deviation (n - 1).

| Measure | Value |
|---------|-------|
| Mean error (mu) | +0.0192 |
| Standard deviation (s) | 0.1115 |
| Share of e within mu +/- 1s | 66.9% (empirical rule: 68%) |
| Share of e within mu +/- 2s | 96.9% (empirical rule: 95%) |
| Band multipliers | forecast x 0.8007 to forecast x 1.2377 |
| Backtest actuals inside the band | 96.7% |

Verdict: the errors follow the 68/95 rule closely, and the band held 96.7% of actuals, so it is usable for ordering. It is measured on the same 360 rows it was built from, so out-of-sample coverage may be a little lower (Assumption).

Band for the 4-week cluster forecast (sum of the SKU-level bands): lower 70,225 units, forecast 87,707 units, upper 108,558 units. `lower_units` and `upper_units` are in `outputs/forecast_next4w.csv`.

## E3: Cold-start SKUs (SKU031 to SKU033)

**(a)** `sql/03_cold_start.sql` lists every SKU with fewer than 4 non-festive weeks in weeks 133 to 144: SKU031, SKU032 and SKU033, each with n = 2 (weeks 141 and 142; weeks 143 and 144 are Navratri).

**(b)** `python cold_start.py` writes `outputs/forecast_cold_start.csv` (12 rows). Baseline = mean of the SKU's own non-festive weeks; multiplier = the category multiplier from Part B at origin 144.

| sku_id | 4-week forecast units | 4-week value |
|--------|-----------------------|--------------|
| SKU031 | 3,550 | INR 2,218,611 |
| SKU032 | 2,927 | INR 1,405,086 |
| SKU033 | 2,271 | INR 420,069 |
| Total | 8,748 | INR 4,043,766 |

This total is not part of the cluster figure for the 30 main SKUs.

**(c) Reality check on Navratri weeks 143 and 144** (predicted = own baseline x category Navratri multiplier)

| sku_id | week_no | baseline | Navratri multiplier | predicted | actual | ape (%) |
|--------|---------|----------|---------------------|-----------|--------|---------|
| SKU031 | 143 | 613.0 | 1.25 | 764.78 | 886 | 13.68 |
| SKU031 | 144 | 613.0 | 1.25 | 764.78 | 718 | 6.51 |
| SKU032 | 143 | 505.5 | 1.25 | 630.66 | 804 | 21.56 |
| SKU032 | 144 | 505.5 | 1.25 | 630.66 | 791 | 20.27 |
| SKU033 | 143 | 304.5 | 1.11 | 337.40 | 409 | 17.51 |
| SKU033 | 144 | 304.5 | 1.11 | 337.40 | 370 | 8.81 |

Mean ape: 14.72%, against 10.39% for the main model in festive weeks (C2). Five of the six predictions are below the actual. The category multipliers already include weeks 143 and 144 of the 30 main SKUs, so this check is not fully out-of-sample and the 14.72% is likely a little optimistic.

**(d) Baseline interval** = baseline +/- 1.96 x (SD / sqrt(n)), sample SD (n - 1).

| sku_id | n | baseline | SD | interval |
|--------|---|----------|----|----------|
| SKU031 | 2 | 613.0 | 59.40 | 530.7 to 695.3 |
| SKU032 | 2 | 505.5 | 84.15 | 388.9 to 622.1 |
| SKU033 | 2 | 304.5 | 43.13 | 244.7 to 364.3 |

Trust these three forecasts much less than the 30 main SKUs. Each baseline rests on n = 2 non-festive weeks, while the main SKUs need at least 4 weeks and have a backtested MAPE of 8.81%. The Navratri check showed a mean ape of 14.72%, and five of six predictions came in below actual. With n = 2, a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic.

## Model card

**What is forecast.** Weekly units and INR value for 30 SKUs of one Mumbai dark-store cluster, for weeks 145 to 148 (6 Oct to 2 Nov 2025), from origin week 144. SKU031 to SKU033 are handled separately (E3).

**Data.** Synthetic daily sales (not Zepto data), 2 Jan 2023 to 5 Oct 2025 (144 weeks), 30,324 rows after cleaning, 33 SKUs.

**Method.**
1. Weekly units = 7 x average of non-blank daily units (R1).
2. Baseline = mean of the SKU's non-festive weeks among the last 12 weeks, at least 4 weeks needed (R2).
3. Festive ratio = festive-week units / baseline for that week (R3).
4. Multiplier = mean ratio per category and festival label, using weeks up to the origin only (R4).
5. Forecast = baseline x multiplier (1 in non-festive weeks) (R5).

**Accuracy bounds** (backtest, origins 94, 113, 134; 360 rows).
- MAPE 8.81% against 16.22% for baseline alone; festive weeks 10.39% against 28.17%; non-festive 7.69% for both.
- Relative error: mean +0.0192, s 0.1115. Band = forecast x 0.8007 to x 1.2377; 96.7% of backtest actuals fell inside.
- Cluster band for weeks 145 to 148: 70,225 to 108,558 units around 87,707.

**Drift risks** (re-fit when triggered).
1. Accuracy: average ape of the latest 4 weeks above 1.5 x the backtest average (above 13.2%).
2. Band coverage: share of the latest 4 weeks' actuals outside the band above 10% (backtest: 3.3%).
3. New SKUs: cold-start SKUs above 10% of all SKUs (now 3 of 33, 9.1%).

**Limitations.**
1. The data is synthetic.
2. Each festival has only two or three past occurrences, so multipliers are averages of few points.
3. The band is measured on the same 360 rows that built it, and does not cover the cold-start SKUs (n = 2).