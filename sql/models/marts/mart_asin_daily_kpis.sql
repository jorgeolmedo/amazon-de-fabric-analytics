WITH orders AS (
    SELECT
        order_date,
        marketplace_id,
        asin,
        category,
        SUM(units_ordered) AS units_ordered,
        SUM(gross_sales_eur) AS gross_sales_eur,
        SUM(refunds_eur) AS refunds_eur,
        SUM(cogs_eur) AS cogs_eur,
        SUM(fba_fees_eur + referral_fees_eur) AS marketplace_fees_eur
    FROM stg_amazon_orders
    GROUP BY 1, 2, 3, 4
),
traffic AS (
    SELECT
        report_date AS order_date,
        marketplace_id,
        asin,
        SUM(sessions) AS sessions,
        SUM(page_views) AS page_views,
        SUM(ad_spend_eur) AS ad_spend_eur
    FROM stg_amazon_traffic_ads
    GROUP BY 1, 2, 3
),
inventory AS (
    SELECT
        snapshot_date AS order_date,
        marketplace_id,
        asin,
        MAX(sellable_units) AS sellable_units
    FROM stg_amazon_inventory
    GROUP BY 1, 2, 3
)
SELECT
    o.order_date,
    o.marketplace_id,
    o.asin,
    o.category,
    o.units_ordered,
    t.sessions,
    t.page_views,
    i.sellable_units,
    ROUND(o.gross_sales_eur - o.refunds_eur, 2) AS net_sales_eur,
    ROUND(t.ad_spend_eur, 2) AS ad_spend_eur,
    ROUND(o.units_ordered::DOUBLE / NULLIF(t.sessions, 0), 4) AS unit_session_pct,
    ROUND(t.ad_spend_eur / NULLIF(o.gross_sales_eur - o.refunds_eur, 0), 4) AS tacos,
    ROUND(
        (o.gross_sales_eur - o.refunds_eur)
        - o.cogs_eur
        - o.marketplace_fees_eur
        - t.ad_spend_eur,
        2
    ) AS contribution_margin_eur
FROM orders o
LEFT JOIN traffic t
    USING (order_date, marketplace_id, asin)
LEFT JOIN inventory i
    USING (order_date, marketplace_id, asin)
ORDER BY o.order_date, o.asin;