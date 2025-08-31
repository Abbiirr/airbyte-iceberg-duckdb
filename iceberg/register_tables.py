from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("RegisterIcebergTables")
    # Only Iceberg here — remove the non-existent Hive artifact
    .config("spark.jars.packages",
            "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0")
    # Tell Spark which Hive Metastore client version to pull from Maven
    .config("spark.sql.hive.metastore.version", "4.0.0")
    .config("spark.sql.hive.metastore.jars", "maven")
    # Iceberg integration
    .config("spark.sql.extensions",
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
    # Replace Spark’s session catalog with Iceberg, backed by HMS
    .config("spark.sql.catalog.spark_catalog",
            "org.apache.iceberg.spark.SparkSessionCatalog")
    .config("spark.sql.catalog.spark_catalog.type", "hive")
    # Point Iceberg to your HMS (works better than the generic spark.hadoop.* key)
    .config("spark.sql.catalog.spark_catalog.uri", "thrift://localhost:19083")
    .config("spark.sql.warehouse.dir", "/tmp/iceberg-warehouse")
    .getOrCreate()
)

tables = ["customer", "account", "kyc_submission", "loan_application"]
for table in tables:
    try:
        spark.sql(f"""
            CREATE TABLE IF NOT EXISTS {table}
            USING iceberg
            LOCATION 'file:///tmp/iceberg-warehouse/default/{table}'
        """)
        print(f"Registered {table}")
    except Exception as e:
        print(f"Failed {table}: {e}")

spark.sql("SHOW TABLES").show()
spark.stop()
