-- Gold validation: metric consistency checks

SELECT CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS check_gold_rows_exist
FROM gold_claims_daily_kpi;

SELECT CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS check_denial_rate_bounds
FROM gold_claims_daily_kpi
WHERE denial_rate < 0 OR denial_rate > 1;

SELECT
    g.claim_date,
    g.total_claims AS gold_total_claims,
    s.silver_total_claims
FROM gold_claims_daily_kpi g
JOIN (
    SELECT claim_date, COUNT(*) AS silver_total_claims
    FROM silver_claims
    GROUP BY claim_date
) s
    ON g.claim_date = s.claim_date;
