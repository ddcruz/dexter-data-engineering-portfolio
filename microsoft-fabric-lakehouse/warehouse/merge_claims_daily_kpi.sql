-- Merge staged KPI rows into warehouse KPI fact table.
-- Replace placeholders for your environment before execution.

MERGE INTO {{target_table}} AS target
USING {{staging_table}} AS source
ON target.claim_date_id = source.claim_date_id
WHEN MATCHED THEN
    UPDATE SET
        target.total_claims = source.total_claims,
        target.approved_claims = source.approved_claims,
        target.denied_claims = source.denied_claims,
        target.total_paid_amount = source.total_paid_amount,
        target.total_approved_amount = source.total_approved_amount,
        target.avg_settlement_days = source.avg_settlement_days,
        target.avg_paid_amount = source.avg_paid_amount,
        target.denial_rate = source.denial_rate,
        target.approval_rate = source.approval_rate,
        target.paid_to_approved_ratio = source.paid_to_approved_ratio
WHEN NOT MATCHED THEN
    INSERT (
        claim_date_id,
        total_claims,
        approved_claims,
        denied_claims,
        total_paid_amount,
        total_approved_amount,
        avg_settlement_days,
        avg_paid_amount,
        denial_rate,
        approval_rate,
        paid_to_approved_ratio
    )
    VALUES (
        source.claim_date_id,
        source.total_claims,
        source.approved_claims,
        source.denied_claims,
        source.total_paid_amount,
        source.total_approved_amount,
        source.avg_settlement_days,
        source.avg_paid_amount,
        source.denial_rate,
        source.approval_rate,
        source.paid_to_approved_ratio
    );
