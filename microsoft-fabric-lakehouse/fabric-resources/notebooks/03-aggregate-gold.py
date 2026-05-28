# pyright: reportMissingImports=false, reportUndefinedVariable=false
# Gold aggregation notebook template for Microsoft Fabric
# Aggregates daily insurance claims KPIs for analytics and semantic modeling.

from pyspark.sql import functions as F

SOURCE_TABLE = "silver_claims"
TARGET_TABLE = "gold_claims_daily_kpi"

silver_df = spark.table(SOURCE_TABLE)

gold_df = (
    silver_df
    .groupBy("claim_date")
    .agg(
        F.count("claim_id").alias("total_claims"),
        F.sum("approved_flag").alias("approved_claims"),
        F.sum("denied_flag").alias("denied_claims"),
        F.sum("paid_amount").alias("total_paid_amount"),
        F.sum("approved_amount").alias("total_approved_amount"),
        F.avg("settlement_days").alias("avg_settlement_days"),
        F.avg("paid_amount").alias("avg_paid_amount"),
        (
            F.sum("denied_flag")
            / F.count("claim_id")
        ).alias("denial_rate"),
        (
            F.sum("approved_flag")
            / F.count("claim_id")
        ).alias("approval_rate")
    )
    .withColumn("paid_to_approved_ratio", F.col("total_paid_amount") / F.col("total_approved_amount"))
)

(
    gold_df
    .write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(TARGET_TABLE)
)

print(f"Gold aggregation complete: {TARGET_TABLE}")
print(f"Rows written: {gold_df.count()}")
