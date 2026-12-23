-- Do not run before the ledger schema is approved (PAY-14).
BEGIN;

CREATE TABLE accounts (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE payments (
    id BIGINT PRIMARY KEY,
    idempotency_key TEXT NOT NULL UNIQUE,
    method TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE ledger_entries (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    payment_id BIGINT NOT NULL REFERENCES payments (id),
    account_id BIGINT NOT NULL REFERENCES accounts (id),
    amount_in_paise BIGINT NOT NULL CHECK (amount_in_paise > 0),
    direction TEXT NOT NULL CHECK (direction IN ('debit', 'credit')),
    created_at TIMESTAMPTZ NOT NULL
);

INSERT INTO accounts (name, type) VALUES ('customer_payments', 'asset'), ('merchant_balance', 'liability');

INSERT INTO payments (id, idempotency_key, method, status, created_at)
SELECT id, 'old-' || id, method, status, created_at FROM transactions;

-- Each successful payment becomes one debit and one credit of the same amount.
INSERT INTO ledger_entries (payment_id, account_id, amount_in_paise, direction, created_at)
SELECT t.id, a.id, t.amount_in_paise,
       CASE a.name WHEN 'customer_payments' THEN 'debit' ELSE 'credit' END,
       t.created_at
FROM transactions t CROSS JOIN accounts a
WHERE t.status = 'succeeded';

COMMIT;
