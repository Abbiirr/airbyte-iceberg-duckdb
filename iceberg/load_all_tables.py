# load_all_tables_nessie.py
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("LoadAllTables") \
    .config("spark.jars.packages",
            "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0,"
            "org.projectnessie.nessie-integrations:nessie-spark-extensions-3.5_2.12:0.76.0,"
            "org.apache.hadoop:hadoop-aws:3.3.4") \
    .config("spark.sql.extensions",
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions,"
            "org.projectnessie.spark.extensions.NessieSparkSessionExtensions") \
    .config("spark.sql.catalog.nessie", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.nessie.catalog-impl", "org.apache.iceberg.nessie.NessieCatalog") \
    .config("spark.sql.catalog.nessie.uri", "http://localhost:19120/api/v2") \
    .config("spark.sql.catalog.nessie.ref", "main") \
    .config("spark.sql.catalog.nessie.warehouse", "s3a://banking-lake/iceberg") \
    .config("spark.hadoop.fs.s3a.endpoint", "http://localhost:19000") \
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin") \
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin123") \
    .config("spark.hadoop.fs.s3a.path.style.access", "true") \
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
    .getOrCreate()

# Create namespace first
spark.sql("CREATE NAMESPACE IF NOT EXISTS nessie.default")

tables = [
    ("account", "s3a://banking-lake/airbyte/data/account/*.parquet"),
    ("customer", "s3a://banking-lake/airbyte/data/customer/*.parquet"),
    ("kyc_submission", "s3a://banking-lake/airbyte/data/kyc_submission/*.parquet"),
    ("loan_application", "s3a://banking-lake/airbyte/data/loan_application/*.parquet"),
]

for table_name, path in tables:
    df = spark.read.parquet(path)
    df.writeTo(f"nessie.default.{table_name}").using("iceberg").createOrReplace()
    print(f"✓ {table_name}: {df.count()} rows")