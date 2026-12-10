-- Pocket ID upgrade v3.12.0, commit a51e198c387113248ca1e05f030db3df87891c3c.
-- Repair only databases that mark this migration as applied but lack its additive column.
ALTER TABLE apis ADD COLUMN access_token_signing_alg TEXT NOT NULL DEFAULT '';
