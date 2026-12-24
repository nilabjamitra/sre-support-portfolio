EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
SELECT order_id, created_at, status, amount_cents
FROM sre_lab.orders
WHERE customer_id = 421
  AND created_at >= TIMESTAMP '2026-03-01'
  AND created_at < TIMESTAMP '2026-10-01'
ORDER BY created_at DESC;
