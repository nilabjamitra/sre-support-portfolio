SELECT count(*) AS total_orders,
       count(DISTINCT order_id) AS unique_orders,
       count(*) FILTER (WHERE amount_cents <= 0 OR amount_cents IS NULL) AS invalid_amounts,
       count(*) FILTER (WHERE status = 'paid') AS paid,
       count(*) FILTER (WHERE status = 'failed') AS failed,
       count(*) FILTER (WHERE status = 'pending') AS pending,
       round(100.0 * count(*) FILTER (WHERE status = 'paid') / NULLIF(count(*), 0), 2) AS paid_pct
FROM sre_lab.orders;
SELECT channel, status, count(*) AS orders, sum(amount_cents) AS gross_cents
FROM sre_lab.orders
GROUP BY channel, status
ORDER BY channel, status;
