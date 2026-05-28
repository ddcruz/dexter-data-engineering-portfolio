# Deployment and Operations

## Deployment Approach
This project uses manual artifact deployment in Fabric UI for portfolio simplicity.

## Deployment Order
1. Create Lakehouse and Warehouse.
2. Import notebooks from fabric-resources/notebooks.
3. Import child pipelines first:
	- fabric-resources/pipelines/bronze-ingest-pipeline.json
	- fabric-resources/pipelines/silver-transform-pipeline.json
	- fabric-resources/pipelines/gold-aggregate-pipeline.json
4. Import recommended master pipeline (notebook-based warehouse sync):
	- fabric-resources/pipelines/master-orchestration-notebook-sync-pipeline.json
5. Configure warehouse-sync-notebook base parameters as needed:
	- apply_merge=false for staging-only runs (default)
	- apply_merge=true to run MERGE into fct_claims_daily_kpi
	- warehouse_target_table can be changed for alternate targets
6. Optional: import script-based master pipeline:
	- fabric-resources/pipelines/master-orchestration-pipeline.json
7. Only for script-based pipeline, replace placeholder after import:
	- REPLACE_WITH_WAREHOUSE_CONNECTION in master pipeline script activity linkedServiceName.referenceName
8. Publish pipeline changes.
9. Run Bronze notebook once to validate source connectivity.
10. Run full pipeline and verify audit outputs.

## Pipeline Import Notes
- The pipeline templates follow a Data Factory style schema for portability.
- The notebook-based master pipeline is the preferred option for cross-tenant import compatibility.
- If Fabric import rejects a property in your tenant version, remove only the rejected property and re-import.
- Keep activity names unchanged to preserve dependency wiring.

## Scheduling
- Recommended schedule: hourly or daily based on source arrival.
- Trigger mode: scheduled plus optional on-demand manual trigger.

## Monitoring
- Track notebook and pipeline run status in Fabric monitoring view.
- Persist row counts and timestamps in an audit table.

## Recovery
1. Fix source/schema issues in landing files.
2. Rerun failed stage only.
3. Rerun complete pipeline when stage-level run is stable.
