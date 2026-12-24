CREATE INDEX IF NOT EXISTS orders_customer_date_idx
ON sre_lab.orders (customer_id, created_at DESC);
ANALYZE sre_lab.orders;
