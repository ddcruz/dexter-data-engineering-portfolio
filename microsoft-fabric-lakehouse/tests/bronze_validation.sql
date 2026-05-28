-- Bronze validation: arrival and null integrity checks

SELECT CASE WHEN COUNT(*) > 0 THEN 'PASS' ELSE 'FAIL' END AS check_rows_exist
FROM bronze_claims_raw;

SELECT CASE WHEN COUNT(*) = 0 THEN 'PASS' ELSE 'FAIL' END AS check_claim_id_not_null
FROM bronze_claims_raw
WHERE claim_id IS NULL;
