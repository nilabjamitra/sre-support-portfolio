-- Transaction releases lock automatically; no change is committed.
BEGIN;
SET LOCAL statement_timeout = '12s';
SELECT order_id FROM sre_lab.orders WHERE order_id = 1 FOR UPDATE;
SELECT pg_sleep(6);
ROLLBACK;
