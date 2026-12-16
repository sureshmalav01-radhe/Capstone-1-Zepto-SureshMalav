# AI log

Tool used for every task below: Claude (Anthropic), in the claude.ai chat. I ran all code myself and compared the output with the numbers in the brief or with my own earlier outputs.

| Task | What I asked | What I checked | What I changed |
|------|--------------|----------------|----------------|
| A1 | Step-by-step help and code for clean_data.py | Ran it: 30,374 to 30,324 rows, 96 to 33 SKU IDs, 12 values blanked, 254 blanks in total | Saved the file in the repository root; no change to the logic |
| A2 | The SQL for the weekly table (R1) | 4,332 rows; SKU031 to SKU033 have 4 weeks each | None |
| A3 | A check script and the README log layout | Ran check_a3.py; 6,167 + 18,021 + 6,136 = 30,324; blanks 242 + 12 = 254 | Filled the table with my script's numbers |
| B1, B2 | forecast.py with baseline, festive_multipliers and make_forecast | 120 rows; week 147 is "Diwali"; SKU031 to SKU033 left out; Diwali week is the peak | None |
| B3 | The ranking SQL with CTEs and window functions | 18 rows; shares are of the whole category | Pasted the result table in README |
| C1 | backtest.py | 360 rows; weeks 95-98, 114-117, 135-138; make_forecast filters week_no <= origin | None |
| C2, C3 | MAPE tables and the accuracy band | Non-festive MAPE is the same for both forecasts; 150 + 210 = 360 rows; cluster band = SKU bands added | Wrote the one-line comments in README |
| D1, D3 | Layout of the prompt and library entry | Fields match the brief; each D2 defect has a check | None |
| D2 | A proof script and a corrected query | Ran the draft and the proofs; found that my draft file had the corrected query pasted by mistake and fixed it; 7 defects, each with a number | Replaced the draft file with the original draft |
| E1 | Memo draft from my figures script | Every figure matches memo_figures.py output; 238 words (counted with markdown symbols) | Final date and wording are my decision |
| E2 | Model card draft | Numbers match C2, C3 and B2 | Thresholds are my choice |
| E3 | cold_start.py and the README section | Recomputed by hand: INR total 4,043,766, mean ape 14.72%, interval of SKU031 | None |
| E4 | Layout of this log | I wrote the entries from my own work | Edited to match what I did |
| E5 | none | | |

## Analysis limits (what the data could not tell me)

- The data is synthetic, so no result says anything about real Zepto demand.
- Each festival has only two or three past occurrences, so every multiplier rests on very few points.
- The band was measured on the same 360 rows that built it, so its real coverage may be lower.
- The Navratri check for SKU031 to SKU033 is not out-of-sample, because the multipliers already contain weeks 143 and 144 of the 30 main SKUs.
- The three new SKUs have n = 2 baseline weeks, so their intervals are optimistic.
- Sales are not the same as demand: the data has no stock-out, promotion or price-change information (each SKU has one fixed price).
- Why festive-week error is higher than non-festive error: cause unknown.
- A blank units_sold could mean many things; the data does not say.