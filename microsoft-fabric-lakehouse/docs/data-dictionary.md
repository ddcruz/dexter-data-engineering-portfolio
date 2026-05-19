# Data Dictionary

## Bronze Layer
### bronze_claims_raw
- claim_id: source claim identifier
- policy_id: source policy identifier
- policyholder_id: source policyholder identifier
- provider_id: source provider identifier
- claim_date: date claim was filed
- settlement_date: date claim was settled
- claim_status: open, approved, denied, paid
- billed_amount: provider billed amount
- approved_amount: approved claim amount
- paid_amount: final paid amount
- ingestion_ts: ingestion timestamp
- source_file: source file name

## Silver Layer
### silver_claims
- claim_id: standardized claim identifier
- policy_id: standardized policy identifier
- policyholder_id: standardized policyholder identifier
- provider_id: standardized provider identifier
- claim_date: normalized date
- settlement_date: normalized date
- claim_status: standardized status
- billed_amount: decimal(18,2)
- approved_amount: decimal(18,2)
- paid_amount: decimal(18,2)
- settlement_days: days from claim to settlement

## Gold Layer
### gold_claims_daily_kpi
- claim_date: aggregation date
- total_claims: number of claims
- total_paid_amount: paid amount sum
- avg_settlement_days: average settlement duration
- denial_rate: denied claims divided by total claims
