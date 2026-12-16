-- Retire coles.com.au from the active daily target roster because it is
-- geo-blocked outside Australia and replaced by summitracing.com (retail / Imperva).
UPDATE bench.targets
SET enabled = FALSE,
    updated_at = NOW()
WHERE domain = 'coles.com.au'
  AND enabled = TRUE;
