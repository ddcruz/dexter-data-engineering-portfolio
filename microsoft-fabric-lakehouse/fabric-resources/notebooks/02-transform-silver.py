# pyright: reportMissingImports=false, reportUndefinedVariable=false
# Silver transformation notebook template for Microsoft Fabric
# Applies conformance, data quality filters, and KPI helper columns.

from pyspark.sql import functions as F

SOURCE_TABLE = "bronze_claims_raw"
TARGET_TABLE = "silver_claims"

bronze_df = spark.table(SOURCE_TABLE)

silver_df = (
    bronze_df
    .dropDuplicates(["claim_id", "claim_date"])
    .withColumn("claim_date", F.to_date("claim_date"))
    .withColumn("settlement_date", F.to_date("settlement_date"))
    .withColumn("claim_status", F.lower(F.trim(F.col("claim_status"))))
    .withColumn(
        "settlement_days",
        F.when(
            F.col("settlement_date").isNotNull(),
            F.greatest(F.lit(0), F.datediff("settlement_date", "claim_date"))
        )
    )
    .withColumn(
        "denied_flag",
        F.when(F.col("claim_status") == F.lit("denied"), F.lit(1)).otherwise(F.lit(0))
    )
    .withColumn(
        "approved_flag",
        F.when(F.col("claim_status").isin("approved", "paid"), F.lit(1)).otherwise(F.lit(0))
    )
    .filter(F.col("claim_id").isNotNull())
    .filter(F.col("policy_id").isNotNull())
    .filter(F.col("policyholder_id").isNotNull())
    .filter(F.col("provider_id").isNotNull())
    .filter(F.col("paid_amount") >= 0)
    .filter(F.col("approved_amount") >= 0)
    .select(
        "claim_id",
        "policy_id",
        "policyholder_id",
        "provider_id",
        "claim_date",
        "settlement_date",
        "claim_status",
        "billed_amount",
        "approved_amount",
        "paid_amount",
        "settlement_days",
        "denied_flag",
        "approved_flag",
        "ingestion_date",
        "ingestion_ts",
        "source_file",
    )
)

(
    silver_df
    .write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(TARGET_TABLE)
)

print(f"Silver transform complete: {TARGET_TABLE}")
print(f"Rows written: {silver_df.count()}")
