SELECT m.sku_id,
       m.sku_name,
       COUNT(w.week_no) AS non_festive_weeks
FROM sku_master m
LEFT JOIN weekly_demand w
       ON w.sku_id = m.sku_id
      AND w.week_no BETWEEN 133 AND 144
      AND w.is_festive_week = 0
      AND w.weekly_units IS NOT NULL
GROUP BY m.sku_id, m.sku_name
HAVING COUNT(w.week_no) < 4
ORDER BY m.sku_id