# Architecture and Design

## Business Goal
Build an insurance-claims analytics platform in Microsoft Fabric that supports operational reporting and KPI tracking.

## End-to-End Flow
1. Source files land in OneLake landing zone.
2. Bronze notebook ingests raw data into Bronze Delta tables.
3. Silver notebook standardizes schema and applies quality rules.
4. Gold notebook computes curated aggregates and business metrics.
5. Warehouse receives dimensional model loads for BI consumption.
6. Power BI connects to Warehouse views for reporting.

## Medallion Mapping
- Bronze: raw ingestion with audit metadata and minimal transformation.
- Silver: cleaned and conformed entities.
- Gold: KPI-ready fact-style aggregates.

## Core Insurance Entities
- Claims
- Policyholders
- Providers
- Policies
- Dates

## Lakehouse vs Warehouse Decisions
- Lakehouse holds ingestion and transformation layers.
- Warehouse serves curated fact and dimension tables for SQL and BI users.
- This separation keeps engineering flexibility while preserving analytic performance.

## Pipeline Orchestration Decisions
- A single master pipeline executes Bronze to Silver to Gold then Warehouse sync.
- Each stage writes an audit record for monitoring.
- Stage failures stop downstream activities and surface an explicit error.
