# Prerequisites

## Required Access
- Microsoft Fabric workspace access with Contributor or Admin role.
- Fabric trial or paid capacity enabled.
- Permission to create Lakehouse, Warehouse, Notebook, and Pipeline artifacts.

## Required Tools
- Power BI Desktop (optional for local report authoring).
- Git client for versioning portfolio artifacts.
- A CSV or Parquet sample claims dataset.

## Power BI Desktop Installation (Windows)
Power BI Desktop was not detected on this machine during setup validation.

Install steps:
1. Open PowerShell as Administrator.
2. Run: choco install powerbi -y --no-progress
3. Verify installation:
	- Test-Path "C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe"
4. If verification returns True, Power BI Desktop is ready.

Notes:
- winget is not available in the current shell environment.
- Chocolatey install requires elevated privileges.

## Fabric Artifacts You Will Create
- 1 Lakehouse for Bronze, Silver, and Gold tables.
- 1 Warehouse for dimensional analytics tables.
- 3 Notebooks (Bronze ingest, Silver transform, Gold aggregate).
- 1 Pipeline orchestrating end-to-end execution.

## Suggested Starter Dataset Columns
- claim_id, policy_id, policyholder_id, provider_id
- claim_date, settlement_date, claim_status
- billed_amount, approved_amount, paid_amount

## Setup Checklist
1. Create a Fabric workspace named portfolio-insurance-fabric.
2. Create a Lakehouse named lh_insurance_claims.
3. Create a Warehouse named wh_insurance_claims.
4. Upload starter files into OneLake Files/landing/claims/.
5. Confirm notebook runtime is available.
