# Silver Specifications

## Purpose
Standardize and conform claims data for reliable downstream modeling.

## Table
- silver_claims

## Rules
- Enforce data types.
- Remove exact duplicates by claim_id plus claim_date.
- Ensure paid_amount and approved_amount are non-negative.
- Calculate settlement_days when settlement_date exists.
