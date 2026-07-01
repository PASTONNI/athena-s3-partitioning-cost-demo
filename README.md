# Athena S3 Partitioning Cost Optimisation Demo

This project demonstrates how storing data in Amazon S3 using a partitioned layout can reduce the amount of data scanned by Amazon Athena.

The project generates fake customer data for June 2026, writes the same dataset to two different S3 locations, registers both datasets in AWS Glue Data Catalog, and compares query performance in Athena.

The goal is to show how partitioning by `year`, `month`, and `day` can improve query efficiency and reduce cost when running analytical queries on S3 data.

---

## Project Overview

Amazon Athena is a serverless query engine that allows you to query data stored in Amazon S3 using SQL.

Athena pricing is based mainly on the amount of data scanned per query. This means that the way data is stored in S3 can directly affect query cost.

In this project, the same customer dataset is stored in two formats:

1. **Partitioned Parquet dataset**
   - Data is written to S3 using `year`, `month`, and `day` as partition columns.
   - Athena can use partition pruning to scan only the relevant folder for a query.

2. **Non-partitioned Parquet dataset**
   - Data is written to S3 without partitioning.
   - Athena has to scan more data before applying the query filter.

---

## Architecture

```text
Python Faker Script
        |
        v
Generate Fake Customer Data
        |
        v
Create Pandas DataFrame
        |
        v
Write Dataset to Amazon S3
        |
        |-------------------------------|
        |                               |
        v                               v
Partitioned Parquet Dataset       Non-Partitioned Parquet Dataset
S3 Bucket 1                       S3 Bucket 2
        |                               |
        v                               v
AWS Glue Data Catalog             AWS Glue Data Catalog
        |                               |
        v                               v
Amazon Athena Query Comparison
        |
        v
Compare Data Scanned and Runtime
```

---

## Technologies Used

- Python
- Faker
- Pandas
- AWS SDK for Python, also known as Boto3
- AWS Wrangler
- Amazon S3
- AWS Glue Data Catalog
- Amazon Athena
- Apache Parquet
- uv for Python dependency management

---

## Dataset Description

The script generates sample fake customer records using the `Faker` Python library.

Each record contains the following columns:

| Column | Description |
|---|---|
| `customer_id` | Unique customer ID generated with UUID |
| `load_date` | Date the record was generated for |
| `year` | Year extracted from `load_date` |
| `month` | Month extracted from `load_date` |
| `day` | Day extracted from `load_date` |
| `name` | Fake customer name |
| `email` | Fake customer email address |
| `phone` | Fake phone number |
| `city` | Fake city |
| `country` | Fake country |

The dataset is generated for:

```text
Start date: 2026-06-01
End date:   2026-06-30
Rows per day: 50,000 to 100,000
```

This produces approximately:

```text
1.5 million to 3 million records
```

---

## Project Structure

```text
athena-s3-partitioning-cost-demo/
│
├── scripts/
│   └── main.py
│
├── README.md
├── pyproject.toml
└── .gitignore
```

---

## How the Script Works

The script performs the following steps:

1. Imports the required Python libraries.
2. Creates AWS Glue databases if they do not already exist.
3. Generates fake customer records for each day in June 2026.
4. Combines the daily data into one Pandas DataFrame.
5. Writes one copy of the data to S3 as a partitioned Parquet dataset.
6. Writes another copy of the same data to S3 as a non-partitioned Parquet dataset.
7. Registers both datasets as tables in AWS Glue Data Catalog.
8. Queries both tables in Athena to compare data scanned and runtime.

---

## S3 Layout

### Partitioned Dataset

The partitioned dataset is written using this partition strategy:

```python
partition_cols=["year", "month", "day"]
```

This creates an S3 layout similar to:

```text
s3://your-partitioned-bucket/customer_data/
│
├── year=2026/
│   └── month=6/
│       ├── day=1/
│       ├── day=2/
│       ├── day=3/
│       ├── ...
│       └── day=30/
```

When Athena queries a specific day using the partition columns, it can scan only the matching partition folder.

Example:

```sql
SELECT customer_id, load_date, country
FROM analytics_db.customers_raw_partitioned
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

Athena only needs to scan:

```text
year=2026/month=6/day=15/
```

---

### Non-Partitioned Dataset

The non-partitioned dataset is written without partition columns.

Example layout:

```text
s3://your-non-partitioned-bucket/customers_non_partitioned/
│
├── file_1.parquet
├── file_2.parquet
└── file_3.parquet
```

A query may look similar from a SQL perspective:

```sql
SELECT customer_id, load_date, country
FROM analytics_non_partitioned_db.customers_raw_non_partitioned
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

However, because the data is not physically organised by partition folders in S3, Athena scans more data before applying the filter.

---

## Sample Athena Query Comparison

The same query pattern was tested against both datasets:

```sql
SELECT customer_id, load_date, country
FROM <database_name>.<table_name>
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

### Result Summary

| Metric | Partitioned Dataset | Non-Partitioned Dataset |
|---|---:|---:|
| Data scanned | 2.18 MB | 33.1 MB |
| Runtime | 1.079 seconds | 1.452 seconds |
| Dataset size | ~170 MB | ~170 MB |

---

## Result Analysis

The partitioned dataset scanned:

```text
2.18 MB
```

The non-partitioned dataset scanned:

```text
33.1 MB
```

The percentage reduction in data scanned was calculated as:

```text
((33.1 - 2.18) / 33.1) * 100
```

Result:

```text
93.4% reduction in data scanned
```

This demonstrates that partitioning the data by date allowed Athena to read only the relevant partition instead of scanning a larger portion of the dataset.

---

## Athena Cost Calculation Example

Amazon Athena charges based on the amount of data scanned by each query.

At the time of this project, Athena SQL query pricing is:

```text
$5.00 per TB of data scanned
```

This means that reducing the amount of data scanned can directly reduce query cost.

In this project, the same query pattern was tested against both the partitioned and non-partitioned datasets.

### Query Used

```sql
SELECT customer_id, load_date, country
FROM <database_name>.<table_name>
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

### Athena Query Results

| Dataset | Data Scanned |
|---|---:|
| Partitioned dataset | 2.18 MB |
| Non-partitioned dataset | 33.1 MB |

### Cost Formula

```text
Query cost = (Data scanned in TB) × $5
```

Using 1 TB = 1,024 GB and 1 GB = 1,024 MB:

```text
1 TB = 1,048,576 MB
```

### Non-Partitioned Query Cost

```text
Data scanned = 33.1 MB

Cost = (33.1 / 1,048,576) × 5
Cost = $0.0001578 per query
```

### Partitioned Query Cost

```text
Data scanned = 2.18 MB

Cost = (2.18 / 1,048,576) × 5
Cost = $0.0000104 per query
```

### Cost Difference Per Query

```text
Saving per query = $0.0001578 - $0.0000104
Saving per query = $0.0001474
```

### Percentage Reduction

```text
Reduction = ((33.1 - 2.18) / 33.1) × 100
Reduction = 93.4%
```

The partitioned dataset reduced the amount of data scanned by approximately:

```text
93.4%
```

### Monthly Query Cost Example

The cost difference looks small in this demo because the dataset is only around 170 MB. However, the same pattern becomes much more important when queries are repeated many times or when the dataset grows.

Assume the same query is executed 10,000 times in a month.

| Dataset | Cost Per Query | 10,000 Queries |
|---|---:|---:|
| Non-partitioned dataset | $0.0001578 | $1.58 |
| Partitioned dataset | $0.0000104 | $0.10 |

Estimated monthly saving:

```text
$1.58 - $0.10 = $1.48
```

### Scaled Production Example

Now imagine the same access pattern on a larger production dataset.

Assume:

```text
Non-partitioned query scans: 1 TB
Partitioned query scans: 70 GB
Athena price: $5 per TB scanned
```

Non-partitioned cost:

```text
1 TB × $5 = $5.00 per query
```

Partitioned cost:

```text
70 GB / 1,024 GB = 0.0684 TB

0.0684 × $5 = $0.34 per query
```

Saving per query:

```text
$5.00 - $0.34 = $4.66
```

If this query runs 1,000 times per month:

```text
Non-partitioned monthly cost = $5.00 × 1,000 = $5,000
Partitioned monthly cost = $0.34 × 1,000 = $340
Estimated monthly saving = $4,660
```

### Key Takeaway

This project uses a small simulated dataset, so the absolute dollar saving is small. However, the percentage reduction in data scanned is significant.

The key lesson is:

> Partitioning helps Athena scan only the data required by the query. As the dataset and query volume grow, this can lead to meaningful cost savings.

---

## Why This Matters

Athena charges based on the amount of data scanned per query. Reducing the amount of scanned data can reduce query cost, especially when working with large datasets.

For a small dataset, the difference may only be a few megabytes. However, in a production environment with gigabytes or terabytes of data, the same design pattern can lead to meaningful cost savings.

This project shows an important data engineering principle:

> Cost optimisation starts before the SQL query is written. It starts with how the data is stored.

---

## Key Lessons Learned

- S3 is not just storage; the folder structure can affect query performance.
- Athena performs better when queries align with partition keys.
- Partitioning helps reduce unnecessary data scanning.
- Parquet improves efficiency because it is a columnar file format.
- Partitioning and Parquet work well together for analytical workloads.
- Poor partition design can create too many small files, so partitioning should match query patterns.
- Data engineers should think about cost, performance, and access patterns when designing data lakes.

---

## Prerequisites

Before running this project, ensure you have:

- An AWS account
- Two existing S3 buckets or two S3 prefixes for the partitioned and non-partitioned datasets
- AWS CLI configured locally
- Python 3.10 or above
- uv installed
- IAM permissions for:
  - Amazon S3
  - AWS Glue
  - Amazon Athena, for querying after the data is written

---

## IAM Permissions Required

The AWS identity running this script needs permission to:

- Create Glue databases
- Create Glue tables
- Write objects to S3
- Read objects from S3
- Use Athena for querying the registered tables

For a learning environment, administrator access may work, but for production environments, use least privilege permissions.

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd athena-s3-partitioning-cost-demo
```

### 2. Install dependencies

This project uses `pyproject.toml` and `uv`.

```bash
uv sync
```

### 3. Configure AWS credentials

Use the AWS CLI:

```bash
aws configure
```

Provide:

```text
AWS Access Key ID
AWS Secret Access Key
Default region name
Default output format
```

Alternatively, use an AWS profile, environment variables, or an IAM role if running from an AWS compute service.

### 4. Update the S3 paths

Open `scripts/main.py` and update the S3 paths to match your own buckets:

```python
PARTITIONED_S3_PATH = "s3://your-partitioned-bucket/customer_data/"
NON_PARTITIONED_S3_PATH = "s3://your-non-partitioned-bucket/customers_non_partitioned/"
```

### 5. Run the script

From the project root:

```bash
uv run python scripts/main.py
```

---

## Running Queries in Athena

After the script completes successfully, open Amazon Athena and select the correct database.

### Partitioned Query

```sql
SELECT customer_id, load_date, country
FROM analytics_db.customers_raw_partitioned
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

### Non-Partitioned Query

```sql
SELECT customer_id, load_date, country
FROM analytics_non_partitioned_db.customers_raw_non_partitioned
WHERE year = 2026
  AND month = 6
  AND day = 15;
```

After each query runs, check the Athena query summary for:

```text
Data scanned
Run time
```

These two metrics are used to compare the partitioned and non-partitioned datasets.

---

## Important Note on Table Names

The recommended table names are:

```text
analytics_db.customers_raw_partitioned
analytics_non_partitioned_db.customers_raw_non_partitioned
```

If your script uses a different table name, update the Athena SQL queries accordingly.

---

## Example pyproject.toml

```toml
[project]
name = "athena-s3-partitioning-cost-demo"
version = "0.1.0"
description = "A simple AWS data engineering project demonstrating how S3 partitioning reduces Athena data scanned and query cost."
readme = "README.md"
requires-python = ">=3.10"

dependencies = [
    "faker",
    "pandas",
    "awswrangler",
    "boto3",
    "pyarrow"
]
```

---

## Example .gitignore

```text
# Python
__pycache__/
*.pyc
.venv/
venv/

# Environment files
.env

# Local data files
*.csv
*.parquet

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

---

## Future Improvements

Possible improvements for this project include:

- Add an architecture diagram.
- Add screenshots of the Athena query results.
- Add cost calculation examples based on Athena pricing.
- Convert the pipeline into an Airflow DAG.
- Add Terraform to provision the S3 buckets, Glue databases, and Athena workgroup.

---

## Conclusion

This project demonstrates how data layout in Amazon S3 affects query performance and cost in Amazon Athena.

By storing the same dataset as both partitioned and non-partitioned Parquet files, the project shows that partitioning can significantly reduce the amount of data scanned when queries filter by the partition columns.

In this test, partitioning reduced the amount of data scanned from 33.1 MB to 2.18 MB, which is approximately a 93.4% reduction.

This is a practical example of how cloud data engineering decisions can directly influence performance and cost.
