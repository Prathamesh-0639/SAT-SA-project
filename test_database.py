
import pandas as pd

from modules.database_manager import (
    create_table,
    insert_soc_records,
    fetch_soc_records,
    count_soc_records
)


# STEP 1: Read cleaned SOC dataset
df = pd.read_csv(
    "data/processed/cleaned_soc_cases.csv"
)

print("SOC dataset loaded successfully!")


# STEP 2: Create database table
create_table()


# STEP 3: Insert records
inserted = insert_soc_records(df)

print("New records inserted:", inserted)


# STEP 4: Count database records
total = count_soc_records()

print("Total records in database:", total)


# STEP 5: Retrieve records
database_data = fetch_soc_records()

print("\nDATABASE RECORDS")

print(database_data.head())


print("\nSAT-SA DATABASE TEST COMPLETED!")
