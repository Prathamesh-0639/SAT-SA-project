
import pandas as pd
from pathlib import Path


# Required columns in SAT-SA SOC records
REQUIRED_COLUMNS = [
    "case_id",
    "entity_id",
    "alert_type",
    "severity",
    "created_at",
    "closed_at",
    "investigation_notes",
    "escalation_status",
    "asset_id",
    "telemetry_status"
]


# Function 1: Read CSV or JSON file
def read_soc_file(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("SOC data file not found.")

    file_extension = file_path.suffix.lower()

    if file_extension == ".csv":
        df = pd.read_csv(file_path)

    elif file_extension == ".json":
        df = pd.read_json(file_path)

    else:
        raise ValueError("Only CSV and JSON files are supported.")

    return df


# Function 2: Validate required columns
def validate_columns(df):

    missing_columns = []

    for column in REQUIRED_COLUMNS:

        if column not in df.columns:
            missing_columns.append(column)

    if len(missing_columns) > 0:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    return True


# Function 3: Clean SOC data
def clean_soc_data(df):

    # Create a copy to protect original data
    df = df.copy()

    # Remove extra spaces from text fields
    text_columns = [
        "case_id",
        "entity_id",
        "alert_type",
        "severity",
        "investigation_notes",
        "escalation_status",
        "asset_id",
        "telemetry_status"
    ]

    for column in text_columns:

        df[column] = df[column].astype("string").str.strip()

    # Standardize severity values
    df["severity"] = df["severity"].str.title()

    # Convert dates into datetime format
    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="coerce"
    )

    df["closed_at"] = pd.to_datetime(
        df["closed_at"],
        errors="coerce"
    )

    # Count duplicate case IDs
    duplicate_count = df["case_id"].duplicated().sum()

    # Remove duplicate case IDs
    df = df.drop_duplicates(
        subset=["case_id"],
        keep="first"
    )

    # Count missing values
    missing_values = df.isnull().sum().to_dict()

    # Check invalid severity values
    valid_severities = [
        "Low",
        "Medium",
        "High",
        "Critical"
    ]

    invalid_severity_count = (
        ~df["severity"].isin(valid_severities)
    ).sum()

    # Generate processing report
    report = {
        "total_records": len(df),
        "duplicate_records_removed": int(duplicate_count),
        "invalid_severity_records": int(invalid_severity_count),
        "missing_values": missing_values
    }

    return df, report


# Function 4: Complete ingestion process
def process_soc_file(file_path):

    print("\nSAT-SA DATA INGESTION STARTED")

    # Read file
    df = read_soc_file(file_path)

    print("File successfully loaded.")

    # Validate columns
    validate_columns(df)

    print("Required columns validated.")

    # Clean data
    cleaned_df, report = clean_soc_data(df)

    print("Data cleaning completed.")

    print("\nINGESTION REPORT")

    print("Total records:", report["total_records"])

    print(
        "Duplicates removed:",
        report["duplicate_records_removed"]
    )

    print(
        "Invalid severity records:",
        report["invalid_severity_records"]
    )

    return cleaned_df, report
