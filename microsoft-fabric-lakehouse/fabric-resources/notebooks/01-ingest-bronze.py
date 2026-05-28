# pyright: reportMissingImports=false, reportUndefinedVariable=false
# Bronze ingestion notebook template for Microsoft Fabric
# Reads insurance claims source data with an explicit schema and writes Bronze Delta output.

from pyspark.sql import functions as F
from pyspark.sql import types as T

SOURCE_PATH = "Files/landing/claims/claims.csv"
TARGET_TABLE = "bronze_claims_raw"

CLAIMS_SCHEMA = T.StructType([
    T.StructField("claim_id", T.StringType(), True),
    T.StructField("policy_id", T.StringType(), True),
    T.StructField("policyholder_id", T.StringType(), True),
    T.StructField("provider_id", T.StringType(), True),
    T.StructField("claim_date", T.StringType(), True),
    T.StructField("settlement_date", T.StringType(), True),
    T.StructField("claim_status", T.StringType(), True),
    T.StructField("billed_amount", T.StringType(), True),
    T.StructField("approved_amount", T.StringType(), True),
    T.StructField("paid_amount", T.StringType(), True),
])

# Read source claims data from OneLake landing zone.
claims_df = (
    spark.read
    .schema(CLAIMS_SCHEMA)
    .option("header", True)
    .csv(SOURCE_PATH)
)

# Add ingestion lineage metadata.
bronze_df = (
    claims_df
    .withColumn("claim_date", F.to_date("claim_date"))
    .withColumn("settlement_date", F.to_date("settlement_date"))
    .withColumn("billed_amount", F.col("billed_amount").cast("decimal(18,2)"))
    .withColumn("approved_amount", F.col("approved_amount").cast("decimal(18,2)"))
    .withColumn("paid_amount", F.col("paid_amount").cast("decimal(18,2)"))
    .withColumn("claim_status", F.lower(F.trim(F.col("claim_status"))))
    .withColumn("ingestion_date", F.current_date())
    .withColumn("ingestion_ts", F.current_timestamp())
    .withColumn("source_file", F.input_file_name())
)

# Write raw Bronze data as Delta table.
(
    bronze_df
    .write
    .format("delta")
    .mode("overwrite")
    .saveAsTable(TARGET_TABLE)
)

null_key_count = (
    bronze_df
    .filter(
        F.col("claim_id").isNull()
        | F.col("policy_id").isNull()
        | F.col("policyholder_id").isNull()
        | F.col("provider_id").isNull()
    )
    .count()
)

print(f"Bronze load complete: {TARGET_TABLE}")
print(f"Rows written: {bronze_df.count()}")
print(f"Rows with missing business keys: {null_key_count}")
