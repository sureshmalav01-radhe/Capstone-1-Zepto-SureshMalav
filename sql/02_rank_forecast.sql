WITH sku_value AS (
    SELECT f.sku_id,
           m.sku_name,
           m.category,
           SUM(f.forecast_units) AS forecast_units,
           SUM(f.value_inr) AS value_inr
    FROM forecast_next4w f
    JOIN sku_master m ON f.sku_id = m.sku_id
    GROUP BY f.sku_id, m.sku_name, m.category
),
ranked AS (
    SELECT sku_id, sku_name, category, forecast_units, value_inr,
           RANK() OVER (PARTITION BY category ORDER BY value_inr DESC) AS rank_in_category,
           value_inr * 100.0 / SUM(value_inr) OVER (PARTITION BY category) AS share_pct
    FROM sku_value
)
SELECT category,
       rank_in_category,
       sku_id,
       sku_name,
       ROUND(forecast_units, 0) AS forecast_units,
       ROUND(value_inr, 0) AS value_inr,
       ROUND(share_pct, 1) AS share_of_category_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category