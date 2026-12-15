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