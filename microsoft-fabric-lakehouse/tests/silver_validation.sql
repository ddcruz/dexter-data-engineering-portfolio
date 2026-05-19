-- Silver validation: uniqueness and conformance checks

SELECT CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS check_duplicate_claim_keys
FROM (
    SELECT claim_id, claim_date, COUNT(*) AS c
    FROM silver_claims
    GROUP BY claim_id, claim_date
    HAVING COUNT(*) > 1
) d;

SELECT CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS check_negative_paid_amount
FROM silver_claims
WHERE paid_amount < 0;
