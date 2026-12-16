# Prompt library

## D1: Prompt for the multiplier step (R2, R3, R4)

**Task**
Write one SQLite query that returns the festive multiplier for each (category, festival_label) pair at forecast origin :origin. It must include the R2 baseline and the R3 ratio it depends on.

**Context**
I am forecasting weekly units per SKU for one dark-store cluster. Weeks are numbered week_no 1 to 144. Use only these tables:

weekly_demand (one row per SKU per week)
- sku_id TEXT
- week_no INTEGER
- week_start TEXT (YYYY-MM-DD)
- is_festive_week INTEGER (1 = festive, 0 = not)
- festival_label TEXT (NULL in non-festive weeks)
- weekly_units REAL (7 x the average of non-blank daily units; can be NULL)
- price_inr INTEGER

sku_master (one row per SKU)
- sku_id TEXT
- sku_name TEXT
- category TEXT
- launch_date TEXT

**Constraints**
1. Use only the tables and columns listed above. Do not use raw_daily_sales.
2. R2 baseline of a SKU for week W = mean weekly_units of its non-festive weeks (is_festive_week = 0, weekly_units IS NOT NULL) among weeks W-12 to W-1. The SKU qualifies only if it has at least 4 such weeks; otherwise leave it out.
3. R3 festive ratio, for a festive week W (is_festive_week = 1) of a qualifying SKU = weekly_units of W divided by the baseline for W.
4. R4 multiplier of a (category, festival_label) pair = mean R3 ratio over all qualifying SKUs of that category and all festive weeks with that label and week_no <= :origin. Use nothing after :origin.
5. Filter non-festive weeks with is_festive_week = 0, never with = ''. A blank weekly_units is never counted as 0.
6. Take :origin as a parameter (for example 144). Do not hard-code week numbers.
7. List assumptions instead of guessing.

**Format**
- One SQLite query in a single code block, built with CTEs, no explanation inside it.
- Output columns: category, festival_label, n_ratios, multiplier (rounded to 4 decimals), sorted by category and festival_label.
- After the query, a short list headed "Assumptions".

---

## D3: Library entry

**Name**
Festive uplift SQL check

**Use When**
You ask an AI assistant for SQL that computes the uplift of a festival week against a baseline of earlier non-festive weeks, by category or by SKU.

**Inputs**
{table_names_and_column_types}, {festival_label_and_year}, {baseline_window_weeks}, {origin_week_no}, {minimum_baseline_weeks}

**Prompt**
Task: Write one SQLite query that returns the uplift of the {festival_label_and_year} week for each category: festival-week units divided by the average weekly units of the {baseline_window_weeks} weeks before it, excluding festive weeks.
Context: Use only these tables and columns: {table_names_and_column_types}. Use only data up to week {origin_week_no}. A baseline needs at least {minimum_baseline_weeks} non-festive weeks.
Constraints: Read the cleaned weekly table, not the raw table. Find the festival week by its festival_label in the calendar, not by a week number you guess. The baseline is the {baseline_window_weeks} weeks immediately before the festival week and uses is_festive_week = 0 only. Weekly units are 7 x the average of non-blank daily units. Blanks are never 0. Use only the columns listed. List assumptions instead of guessing.
Format: One query in a code block, output columns category, festival_units, base_units, n_baseline_weeks, uplift (2 decimals), then a list of assumptions.

**Check Before Sending**
- [ ] The query reads the cleaned weekly table (not raw_daily_sales), so duplicate rows are not summed twice. (Draft defect: 50 duplicates, 30,374 vs 30,324 rows.)
- [ ] Entry errors are already blank (units above 1,000). (Draft defect: 12 rows, maximum 8,294.)
- [ ] sku_id is cleaned before any join, and the row count is the same before and after each join. (Draft defect: INNER JOIN dropped 2,149 rows.)
- [ ] The festival week is chosen by festival_label, and the week_no is checked against the calendar. (Draft defect: week 95 is Diwali run-up; Diwali is week 96.)
- [ ] The baseline window is the weeks immediately before the festival week. (Draft defect: weeks 83 to 94 instead of 84 to 95.)
- [ ] The baseline filters is_festive_week = 0 and reports n_baseline_weeks. (Draft defect: festive weeks 86, 88, 92 and 93 were inside the window.)
- [ ] Weekly units use 7 x average of non-blank days, and blanks are not turned into 0. (Draft defect: SUM ignored 242 blank rows.)
- [ ] The result is compared with one known number I computed by hand before I trust it.

**Last Updated**
2026-12-16