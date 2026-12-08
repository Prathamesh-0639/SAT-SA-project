
import sqlite3
import pandas as pd
from pathlib import Path


# Find the main SAT-SA project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Database file location
DATABASE_PATH = PROJECT_DIR / "database" / "sat_sa.db"


# FUNCTION 1: Connect to SQLite database
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    return connection


# FUNCTION 2: Create SOC cases table
def create_table():

    connection = get_connection()

    cursor = connection.cursor()

    create_table_query = """
    CREATE TABLE IF NOT EXISTS soc_cases (

        case_id TEXT PRIMARY KEY,
        entity_id TEXT NOT NULL,
        alert_type TEXT,
        severity TEXT,
        created_at TEXT,
        closed_at TEXT,
        investigation_notes TEXT,
        escalation_status TEXT,
        asset_id TEXT,
        telemetry_status TEXT

    )
    """

    cursor.execute(create_table_query)

    connection.commit()

    connection.close()

    print("SOC cases table created successfully!")


# FUNCTION 3: Insert SOC records into database
def insert_soc_records(df):

    connection = get_connection()

    cursor = connection.cursor()

    insert_query = """
    INSERT OR IGNORE INTO soc_cases (

        case_id,
        entity_id,
        alert_type,
        severity,
        created_at,
        closed_at,
        investigation_notes,
        escalation_status,
        asset_id,
        telemetry_status

    )

    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    inserted_count = 0

    for _, row in df.iterrows():

        values = []

        for column in df.columns:

            value = row[column]

            # Convert missing values into SQL NULL
            if pd.isna(value):
                value = None

            # Convert date values into strings
            elif isinstance(value, (pd.Timestamp,)):
                value = value.isoformat()

            else:
                value = str(value)

            values.append(value)

        cursor.execute(insert_query, values)

        inserted_count += cursor.rowcount

    connection.commit()

    connection.close()

    print("SOC records inserted successfully!")

    return inserted_count


# FUNCTION 4: Retrieve SOC records
def fetch_soc_records():

    connection = get_connection()

    query = "SELECT * FROM soc_cases"

    df = pd.read_sql_query(query, connection)

    connection.close()

    return df


# FUNCTION 5: Count total SOC records
def count_soc_records():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM soc_cases"
    )

    result = cursor.fetchone()[0]

    connection.close()

    return result
