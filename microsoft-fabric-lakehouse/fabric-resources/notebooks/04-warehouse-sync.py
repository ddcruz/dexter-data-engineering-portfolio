# pyright: reportMissingImports=false, reportUndefinedVariable=false
# Warehouse sync notebook template for Microsoft Fabric
# Uses Spark SQL to prepare analytics-ready warehouse sync outputs.

from pyspark.sql import functions as F

# Parameters can be overridden by notebook activity base parameters.
GOLD_SOURCE_TABLE = globals().get("gold_source_table", "gold_claims_daily_kpi")
WAREHOUSE_STAGING_TABLE = globals().get("warehouse_staging_table", "wh_stage_claims_daily_kpi")
WAREHOUSE_TARGET_TABLE = globals().get("warehouse_target_table", "fct_claims_daily_kpi")
APPLY_MERGE = str(globals().get("apply_merge", "false")).lower() == "true"

gold_df = spark.table(GOLD_SOURCE_TABLE)

warehouse_df = (
    gold_df
    .withColumn("claim_date_id", F.date_format(F.col("claim_date"), "yyyyMMdd").cast("int"))
    .select(
        "claim_date_id",
        "total_claims",
        "approved_claims",
        "denied_claims",
        "total_paid_amount",
        "total_approved_amount",
        "avg_settlement_days",
        "avg_paid_amount",
        "denial_rate",
        "approval_rate",
        "paid_to_approved_ratio",
    )
)

(
    warehouse_df
    .write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(WAREHOUSE_STAGING_TABLE)
)

merge_sql = f"""
MERGE INTO {WAREHOUSE_TARGET_TABLE} AS target
USING {WAREHOUSE_STAGING_TABLE} AS source
ON target.claim_date_id = source.claim_date_id
WHEN MATCHED THEN
    UPDATE SET
        target.total_claims = source.total_claims,
        target.approved_claims = source.approved_claims,
        target.denied_claims = source.denied_claims,
        target.total_paid_amount = source.total_paid_amount,
        target.total_approved_amount = source.total_approved_amount,
        target.avg_settlement_days = source.avg_settlement_days,
        target.avg_paid_amount = source.avg_paid_amount,
        target.denial_rate = source.denial_rate,
        target.approval_rate = source.approval_rate,
        target.paid_to_approved_ratio = source.paid_to_approved_ratio
WHEN NOT MATCHED THEN
    INSERT (
        claim_date_id,
        total_claims,
        approved_claims,
        denied_claims,
        total_paid_amount,
        total_approved_amount,
        avg_settlement_days,
        avg_paid_amount,
        denial_rate,
        approval_rate,
        paid_to_approved_ratio
    )
    VALUES (
        source.claim_date_id,
        source.total_claims,
        source.approved_claims,
        source.denied_claims,
        source.total_paid_amount,
        source.total_approved_amount,
        source.avg_settlement_days,
        source.avg_paid_amount,
        source.denial_rate,
        source.approval_rate,
        source.paid_to_approved_ratio
    )
"""

if APPLY_MERGE:
    spark.sql(merge_sql)
    print(f"Warehouse merge applied to target: {WAREHOUSE_TARGET_TABLE}")
else:
    print("Warehouse merge skipped. Set apply_merge=true to apply MERGE.")
    print("Reference SQL template: warehouse/merge_claims_daily_kpi.sql")

print(f"Warehouse sync staging complete: {WAREHOUSE_STAGING_TABLE}")
print(f"Rows staged: {warehouse_df.count()}")
