# query_iceberg.py
import duckdb

conn = duckdb.connect()

# Setup extensions and S3
conn.execute("""
    INSTALL iceberg;
    LOAD iceberg;
    INSTALL httpfs;
    LOAD httpfs;

    SET s3_endpoint='localhost:19000';
    SET s3_access_key_id='minioadmin';
    SET s3_secret_access_key='minioadmin123';
    SET s3_url_style='path';
    SET s3_use_ssl=false;
""")

# Query Iceberg table
result = conn.execute("""
                      SELECT *
                      FROM iceberg_scan('s3://banking-lake/iceberg/data/transactions') LIMIT 10
                      """).fetchall()

print(result)