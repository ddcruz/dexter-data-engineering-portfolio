-- BI-facing view joining claim facts to common dimensions.

CREATE OR ALTER VIEW vw_fact_claims_with_dims AS
SELECT
    f.claim_id,
    d.full_date AS claim_date,
    p.policy_type,
    ph.policyholder_name,
    ph.policyholder_segment,
    pr.provider_name,
    pr.provider_type,
    f.claim_status,
    f.billed_amount,
    f.approved_amount,
    f.paid_amount,
    f.settlement_days
FROM fct_claims f
INNER JOIN dim_date d
    ON f.claim_date_id = d.date_id
INNER JOIN dim_policy p
    ON f.policy_id = p.policy_id
INNER JOIN dim_policyholder ph
    ON f.policyholder_id = ph.policyholder_id
INNER JOIN dim_provider pr
    ON f.provider_id = pr.provider_id;
