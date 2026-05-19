# Gold Specifications

## Purpose
Publish business metrics and aggregates for reporting.

## Table
- gold_claims_daily_kpi

## KPIs
- total_claims
- total_paid_amount
- avg_settlement_days
- denial_rate

## Rules
- One record per claim_date.
- Metrics must be reproducible from silver_claims.
