-- Migration 0015: Record whether a browser attempt hit the shared page-load cap (LOAD_CAP_MS).

ALTER TABLE bench.attempts
    ADD COLUMN IF NOT EXISTS load_capped BOOLEAN NOT NULL DEFAULT FALSE;
