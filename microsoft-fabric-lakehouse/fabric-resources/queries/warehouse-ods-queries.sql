-- Warehouse reconciliation and exploration queries

SELECT
    d.full_date,
    SUM(f.paid_amount) AS total_paid
FROM fct_claims f
JOIN dim_date d ON f.claim_date_id = d.date_id
GROUP BY d.full_date
ORDER BY d.full_date;

SELECT
    claim_status,
    COUNT(*) AS total_claims,
    SUM(paid_amount) AS total_paid
FROM fct_claims
GROUP BY claim_status;
