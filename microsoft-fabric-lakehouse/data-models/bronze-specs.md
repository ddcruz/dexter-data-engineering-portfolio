# Bronze Specifications

## Purpose
Capture raw claims data with minimal transformation and full lineage.

## Table
- bronze_claims_raw

## Rules
- Preserve all source columns as-is.
- Add ingestion metadata columns.
- Partition by ingestion date when practical.
