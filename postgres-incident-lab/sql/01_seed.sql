-- All rows are deterministic synthetic orders. Run only in the lab database.
CREATE SCHEMA IF NOT EXISTS sre_lab;
DROP TABLE IF EXISTS sre_lab.orders;
CREATE TABLE sre_lab.orders (
    order_id bigint PRIMARY KEY,
    customer_id integer NOT NULL,
    created_at timestamp NOT NULL,
    channel text NOT NULL CHECK (channel IN ('web','mobile','store')),
    status text NOT NULL CHECK (status IN ('paid','pending','failed')),
    amount_cents integer NOT NULL CHECK (amount_cents > 0)
);
INSERT INTO sre_lab.orders
SELECT i, 1 + i % 1000,
       TIMESTAMP '2026-01-01' + (i % 365) * interval '1 day',
       (ARRAY['web','mobile','store'])[1 + i % 3],
       CASE WHEN i % 20 = 0 THEN 'failed'
            WHEN i % 11 = 0 THEN 'pending' ELSE 'paid' END,
       100 + i % 75000
FROM generate_series(1, 60000) AS g(i);
ANALYZE sre_lab.orders;
