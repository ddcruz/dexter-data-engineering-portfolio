# Power BI Semantic Model Starter

## Goal
Define a clean semantic layer for insurance claims analytics using Fabric Warehouse outputs.

## Recommended Tables in Model
- dim_date
- dim_policyholder
- dim_provider
- dim_policy
- fct_claims
- fct_claims_daily_kpi
- vw_fact_claims_with_dims

## Relationship Design
- dim_date[date_id] 1-to-many fct_claims[claim_date_id]
- dim_policyholder[policyholder_id] 1-to-many fct_claims[policyholder_id]
- dim_provider[provider_id] 1-to-many fct_claims[provider_id]
- dim_policy[policy_id] 1-to-many fct_claims[policy_id]

Use single-direction filters from dimensions to facts.

## KPI Definitions
- Total Claims: number of claims in filter context.
- Total Paid Amount: sum of paid claim amount.
- Total Approved Amount: sum of approved claim amount.
- Denied Claims: number of claims with denied status.
- Denial Rate: denied claims divided by total claims.
- Approval Rate: approved or paid claims divided by total claims.
- Average Settlement Days: average number of days from claim to settlement.
- Paid to Approved Ratio: total paid amount divided by total approved amount.

## DAX Measures
```DAX
Total Claims = COUNTROWS(fct_claims)

Total Paid Amount = SUM(fct_claims[paid_amount])

Total Approved Amount = SUM(fct_claims[approved_amount])

Denied Claims =
CALCULATE(
    COUNTROWS(fct_claims),
    fct_claims[claim_status] = "denied"
)

Denial Rate = DIVIDE([Denied Claims], [Total Claims])

Approved Claims =
CALCULATE(
    COUNTROWS(fct_claims),
    fct_claims[claim_status] IN { "approved", "paid" }
)

Approval Rate = DIVIDE([Approved Claims], [Total Claims])

Average Settlement Days = AVERAGE(fct_claims[settlement_days])

Paid to Approved Ratio = DIVIDE([Total Paid Amount], [Total Approved Amount])
```

## Time Intelligence Measures
```DAX
Total Paid Amount YTD =
TOTALYTD(
    [Total Paid Amount],
    dim_date[full_date]
)

Total Claims MTD =
TOTALMTD(
    [Total Claims],
    dim_date[full_date]
)

Total Paid Amount Prior Month =
CALCULATE(
    [Total Paid Amount],
    DATEADD(dim_date[full_date], -1, MONTH)
)
```

## Starter Report Pages
1. Claims Overview: total claims, paid amount, denial rate trend.
2. Provider Performance: paid amount by provider and specialty.
3. Policyholder Segments: claims by segment and state.
4. Operational Quality: settlement days distribution and outliers.

## Modeling Notes
- Keep numeric columns in facts and descriptive attributes in dimensions.
- Hide surrogate keys from report view.
- Use explicit measures instead of implicit summarization for key metrics.
- Format rates as percentages and monetary measures with currency formatting.
