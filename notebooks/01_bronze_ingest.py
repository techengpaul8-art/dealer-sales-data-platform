# Databricks notebook source
from pyspark.sql import functions as F

CATALOG = "workspace"
SCHEMA = "dealer_sales"
RAW_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/raw"
TABLES = ["dealers", "customers", "sales"]

# COMMAND ----------

for name in TABLES:
    df = (
        spark.read
        .option("header", True)
        .csv(f"{RAW_PATH}/{name}.csv")
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_file", F.col("_metadata.file_path"))
    )
    (
        df.write
        .format("delta")
        .mode("overwrite")
        .saveAsTable(f"{CATALOG}.{SCHEMA}.bronze_{name}")
    )
    print(f"bronze_{name}: {df.count()} rows")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM workspace.dealer_sales.bronze_sales LIMIT 10