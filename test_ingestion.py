
from modules.ingestion import process_soc_file

# Input file
input_file = "data/sample/soc_cases.csv"

# Process SOC data
cleaned_data, report = process_soc_file(input_file)

# Display first five records
print("\nPROCESSED SOC DATA")

print(cleaned_data.head())

# Save cleaned data
cleaned_data.to_csv(
    "data/processed/cleaned_soc_cases.csv",
    index=False
)

print("\nCleaned data saved successfully!")
