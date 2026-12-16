# D2: Audit of the AI draft (Diwali-week uplift by category, 2024)

Run: `python ai/d2_proofs.py` (draft in `ai/d2_draft_original.sql`, corrected query in `ai/d2_corrected.sql`).
The draft was run unchanged on the raw tables.

## Defects found

| # | Defect | Proof (number or query result) | Fix |
|---|--------|--------------------------------|-----|
| 1 | Wrong week: the draft uses week_no = 95 as "Diwali week" | calendar: week 95 (2024-10-21) = "Diwali run-up"; week 96 (2024-10-28) = "Diwali" | Use week 96, and filter on festival_label = 'Diwali' |
| 2 | Baseline window is misaligned: weeks 83 to 94 are not the 12 weeks before Diwali | The 12 weeks before week 96 are weeks 84 to 95 | Use weeks 84 to 95 |
| 3 | Festive weeks are not excluded from the baseline | Weeks 86 (Raksha Bandhan), 88 (Ganesh Chaturthi), 92 and 93 (Navratri) are festive and sit inside 83 to 94; weeks 84 to 95 have only 7 non-festive weeks (n_weeks = 7) | Add is_festive_week = 0 to the baseline |
| 4 | Raw table has exact duplicate rows | 30,374 raw rows vs 30,324 distinct rows (50 duplicates) | Read the cleaned data (weekly_demand) |
| 5 | Entry errors are summed in | 12 rows have units_sold above 1,000; the largest is 8,294 | Blank them (rule 4 of A1), already done in the cleaned data |
| 6 | INNER JOIN to sku_master silently drops rows | 2,149 of 30,374 raw rows (7.1%) have a sku_id (lowercase or trailing space) that does not match sku_master | Clean sku_id first (A1 rule 2), then join |
| 7 | SUM ignores blank days instead of using R1 (7 x average of non-blank days) | 242 blank units_sold rows in the raw table | Use weekly_units from weekly_demand (7 x AVG) |

## Before and after: uplift by category

| Category | Draft uplift (raw tables) | Corrected uplift (weekly_demand) |
|----------|---------------------------|----------------------------------|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

Corrected detail (units per week):

| Category | Diwali-week units | Baseline units | Non-festive weeks used | Uplift |
|----------|-------------------|----------------|------------------------|--------|
| Beverages | 3,970 | 3,383 | 7 | 1.17 |
| Diyas & Decor | 3,033 | 942 | 7 | 3.22 |
| Dry Fruits | 2,689 | 1,184 | 7 | 2.27 |
| Snacks | 6,813 | 3,683 | 7 | 1.85 |
| Staples | 5,162 | 4,060 | 7 | 1.27 |
| Sweets | 3,670 | 1,493 | 7 | 2.46 |

## Why the values differ

The draft divided the Diwali run-up week (week 95) by a baseline that contained festive weeks, so the numerator was too low and the denominator too high; for example Diyas & Decor has a draft baseline of 1,280 against a corrected baseline of 942, and its uplift moves from 1.49 to 3.22. The corrected query also uses cleaned data, so duplicates, entry errors and unmatched sku_id rows no longer distort the sums. I did not measure the effect of each defect separately, so the table shows their combined effect.