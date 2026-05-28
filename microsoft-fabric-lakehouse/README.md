# Microsoft Fabric Lakehouse

## Project Overview
Portfolio project implementing an insurance-claims Lakehouse plus Warehouse architecture in Microsoft Fabric.

The solution demonstrates:
- OneLake landing ingestion
- Medallion modeling (Bronze, Silver, Gold)
- Warehouse dimensional modeling
- Pipeline orchestration
- Data quality validation

## Architecture Diagram

```mermaid
flowchart TD
                                A[Insurance Claims Source Files] --> B[OneLake Landing]
                                B --> C[Bronze Lakehouse Tables]
                                C --> D[Silver Conformed Tables]
                                D --> E[Gold KPI Tables]
                                E --> F[Fabric Warehouse]
                                F --> G[Power BI Reporting]
```

## Tech Stack
- Microsoft Fabric
- OneLake
- Spark Notebooks
- Fabric Pipelines
- Fabric Warehouse SQL
- Power BI

## Project Structure
```text
microsoft-fabric-lakehouse/
        README.md
        prerequisites.md
        architecture.md
        deployment.md
        data-models/
                bronze-specs.md
                silver-specs.md
                gold-specs.md
        docs/
                data-dictionary.md
                pipeline-monitoring.md
                power-bi-semantic-model.md
        fabric-resources/
                notebooks/
                        01-ingest-bronze.py
                        02-transform-silver.py
                        03-aggregate-gold.py
                        04-warehouse-sync.py
                pipelines/
                        bronze-ingest-pipeline.json
                        silver-transform-pipeline.json
                        gold-aggregate-pipeline.json
                        master-orchestration-pipeline.json
                        master-orchestration-notebook-sync-pipeline.json
                queries/
                        bronze-quality-checks.sql
                        warehouse-ods-queries.sql
        warehouse/
                dim_tables.sql
                fct_tables.sql
                merge_claims_daily_kpi.sql
                views/
                        fact_claims_with_dims.sql
        tests/
                bronze_validation.sql
                silver_validation.sql
                gold_validation.sql
        scripts/
                setup-workspace.py
                seed-sample-data.py
```

## Medallion Design
### Bronze
- Stores raw claim ingestion data with lineage metadata.
- Main table: bronze_claims_raw.

### Silver
- Standardizes datatypes, de-duplicates records, and applies quality checks.
- Main table: silver_claims.

### Gold
- Publishes KPI-ready aggregates for analytics.
- Main table: gold_claims_daily_kpi.

## Warehouse Model
Dimensions:
- dim_date
- dim_policyholder
- dim_provider
- dim_policy

Facts:
- fct_claims
- fct_claims_daily_kpi

BI View:
- vw_fact_claims_with_dims

## How to Run
1. Follow setup steps in prerequisites.md.
2. Optionally generate sample claims data:
         - python scripts/seed-sample-data.py
3. Upload claims CSV to OneLake landing path used in 01-ingest-bronze.py.
4. Import notebooks from fabric-resources/notebooks.
5. Execute notebooks in order:
         1) 01-ingest-bronze.py
         2) 02-transform-silver.py
         3) 03-aggregate-gold.py
6. Create Warehouse objects using:
         - warehouse/dim_tables.sql
         - warehouse/fct_tables.sql
         - warehouse/merge_claims_daily_kpi.sql
         - warehouse/views/fact_claims_with_dims.sql
7. Import pipeline templates from fabric-resources/pipelines.
8. Run recommended import-friendly pipeline:
         - master-orchestration-notebook-sync-pipeline.json
         - default behavior stages data only
         - set apply_merge=true in warehouse-sync-notebook base parameters to execute MERGE into fct_claims_daily_kpi
9. Optional alternative: run master-orchestration-pipeline.json and replace placeholder value REPLACE_WITH_WAREHOUSE_CONNECTION before execution.
10. Run data quality checks from tests/.
11. Build semantic model and measures using docs/power-bi-semantic-model.md.

## Warehouse Sync Run Modes
Use the apply_merge base parameter in warehouse-sync-notebook to control behavior:

| Environment | apply_merge | Result | Recommended Use |
| --- | --- | --- | --- |
| Development | false | Stages data only in wh_stage_claims_daily_kpi | Fast iteration and schema validation |
| Test/UAT | true | Stages and merges into fct_claims_daily_kpi | Validate end-to-end KPI loads |
| Demo/Portfolio | true | Full pipeline output visible in warehouse facts | Showcase complete business flow |

Tip: keep apply_merge=false while changing transformations, then switch to true for final verification runs.

## Validation Checks
- Bronze: row arrival and required key checks.
- Silver: duplicate and non-negative amount checks.
- Gold: KPI bounds and reconciliation checks.

## Design Decisions
- Fabric chosen to unify ingestion, transformation, SQL analytics, and BI in one platform.
- Lakehouse handles engineering workflows; Warehouse serves curated dimensional analytics.
- Beginner-friendly structure with intermediate modeling practices.

## Future Enhancements
- Add slowly changing dimensions for policyholder history.
- Add near real-time ingestion path.
- Add semantic model automation and CI validation.

## Key Learnings
- Medallion architecture helps separate ingestion reliability from business-ready analytics.
- Separating Lakehouse and Warehouse simplifies both engineering and BI usage.
- Early quality checks reduce downstream reporting issues.
