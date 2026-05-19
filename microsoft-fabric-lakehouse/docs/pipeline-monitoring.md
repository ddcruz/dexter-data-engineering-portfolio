# Pipeline Monitoring

## Metrics to Track
- Bronze ingest row count
- Silver accepted row count
- Silver rejected row count
- Gold KPI output row count
- Stage duration in seconds

## Audit Table Fields
- pipeline_run_id
- stage_name
- status
- started_at
- completed_at
- input_row_count
- output_row_count
- error_message

## Alert Recommendations
- Stage failure: immediate alert.
- Row count variance above 30 percent from prior run: warning alert.
- Pipeline runtime above 2x baseline: warning alert.

## Operational Runbook
1. Identify failed stage in Fabric monitoring.
2. Inspect notebook logs for schema or data quality failures.
3. Apply data fix or mapping fix.
4. Rerun failed stage.
5. Rerun full pipeline and validate row counts.
