from faker import Faker
import pandas as pd
import awswrangler as wr
import boto3
import random
from datetime import date, timedelta

""" 
# Project: Athena Cost Optimisation Using S3 Partitioning
# Description:
# This script generates fake customer data, writes one copy
# to S3 as a partitioned Parquet dataset, and writes another
# copy as a non-partitioned Parquet dataset for comparison in Athena.
"""


# Initialize faker
fake = Faker()

#creating databases in glue 

S3_PATH = "s3://amz-s3-glue-athena-test/customer_data/"
DATABASE = "analytics_db"
TABLE = "customers_raw"

# Setup the client connection
glue_client = boto3.client("glue")

# create partioned database
try:
    glue_client.create_database(
        DatabaseInput={
            'Name': DATABASE
            },
        )
    print(f"database '{DATABASE}' created ")
except glue_client.exceptions.AlreadyExistsException:
    print(f"Glue database '{DATABASE}' already exists.")
    
    
# create Non_ partioned database    
try:
    glue_client.create_database(
        DatabaseInput={
            'Name': 'analytics_non_partitioned_db'
            },
        )
    print(f"database 'analytics_non_partitioned_db' created ")
except glue_client.exceptions.AlreadyExistsException:
    print(f"Glue database 'analytics_non_partitioned_db' already exists.")
    
    

# Generating sample customer data using faker library

def generate_customers(n, load_date):
    records = []
    
    for _ in range(n):
        records.append({
            "customer_id":  fake.uuid4(),
            "name":         fake.name(),
            "email":        fake.email(),
            "phone":        fake.phone_number(),
            "city":         fake.city(),
            "country":      fake.country(),
            "load_date":    load_date,
            "year": load_date.year,
            "month": load_date.month,
            "day": load_date.day
            
        })
    return pd.DataFrame(records)

start_date = date(2026, 6, 1)
end_date = date(2026, 6, 30)

all_dataframes = []

current_date = start_date

while current_date <= end_date:
    rows_for_day = random.randint(50000, 100000)

    print(f"Generating {rows_for_day} records for {current_date}")

    daily_df = generate_customers(rows_for_day, current_date)
    all_dataframes.append(daily_df)

    current_date += timedelta(days=1)


df = pd.concat(all_dataframes, ignore_index=True)

df = df[["customer_id", "load_date", "year", "month", "day", "name", "email", "phone", "city", "country"]]
print(df.head())


# write data to partitioned bucket

wr.s3.to_parquet(
    df=df,
    path=S3_PATH,
    dataset=True,
    mode="overwrite",
    database=DATABASE,
    table=TABLE,
    partition_cols=["year", "month", "day"]
)

print("Done! Table registered in Glue.")


# write data to non_partitioned bucket

wr.s3.to_parquet(
    df=df,
    path="s3://amz-s3-glue-athena-test2/customers_non_partitioned/",
    dataset=True,
    mode="overwrite",
    database="analytics_non_partitioned_db",
    table="customers_raw_non_partitioned"
)

print("Done! Table registered in non partitioned Glue.")