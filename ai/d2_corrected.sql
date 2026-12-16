WITH wk AS (
    SELECT m.category, w.week_no, w.is_festive_week, w.festival_label,
           SUM(w.weekly_units) AS units
    FROM weekly_demand w
    JOIN sku_master m ON w.sku_id = m.sku_id
    GROUP BY m.category, w.week_no, w.is_festive_week, w.festival_label
),
base AS (
    SELECT category, AVG(units) AS base_units, COUNT(*) AS n_weeks
    FROM wk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category,
       ROUND(w.units, 0) AS diwali_week_units,
       ROUND(b.base_units, 0) AS base_units,
       b.n_weeks,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
JOIN base b ON w.category = b.category
WHERE w.week_no = 96 AND w.festival_label = 'Diwali'
ORDER BY w.category