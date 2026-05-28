-- Bronze quality checks

SELECT COUNT(*) AS total_rows
FROM bronze_claims_raw;

SELECT COUNT(*) AS null_claim_ids
FROM bronze_claims_raw
WHERE claim_id IS NULL;

SELECT source_file, COUNT(*) AS rows_per_file
FROM bronze_claims_raw
GROUP BY source_file;
