-- Fact tables for insurance claims analytics warehouse.

CREATE TABLE IF NOT EXISTS fct_claims (
    claim_id VARCHAR(100) NOT NULL,
    policy_id VARCHAR(100) NOT NULL,
    policyholder_id VARCHAR(100) NOT NULL,
    provider_id VARCHAR(100) NOT NULL,
    claim_date_id INT NOT NULL,
    settlement_date_id INT,
    claim_status VARCHAR(50) NOT NULL,
    billed_amount DECIMAL(18,2),
    approved_amount DECIMAL(18,2),
    paid_amount DECIMAL(18,2),
    settlement_days INT,
    ingestion_ts TIMESTAMP,
    PRIMARY KEY (claim_id),
    CONSTRAINT fk_claim_policy FOREIGN KEY (policy_id) REFERENCES dim_policy(policy_id),
    CONSTRAINT fk_claim_policyholder FOREIGN KEY (policyholder_id) REFERENCES dim_policyholder(policyholder_id),
    CONSTRAINT fk_claim_provider FOREIGN KEY (provider_id) REFERENCES dim_provider(provider_id),
    CONSTRAINT fk_claim_date FOREIGN KEY (claim_date_id) REFERENCES dim_date(date_id)
);

CREATE TABLE IF NOT EXISTS fct_claims_daily_kpi (
    claim_date_id INT NOT NULL,
    total_claims BIGINT,
    approved_claims BIGINT,
    denied_claims BIGINT,
    total_paid_amount DECIMAL(18,2),
    total_approved_amount DECIMAL(18,2),
    avg_settlement_days DECIMAL(18,4),
    avg_paid_amount DECIMAL(18,4),
    denial_rate DECIMAL(18,4),
    approval_rate DECIMAL(18,4),
    paid_to_approved_ratio DECIMAL(18,4),
    PRIMARY KEY (claim_date_id),
    CONSTRAINT fk_kpi_claim_date FOREIGN KEY (claim_date_id) REFERENCES dim_date(date_id)
);
