BEGIN;
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '5s';
SELECT order_id FROM sre_lab.orders WHERE order_id = 1 FOR UPDATE;
ROLLBACK;
