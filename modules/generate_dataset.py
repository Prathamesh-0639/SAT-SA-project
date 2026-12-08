
import pandas as pd
import random
from datetime import datetime, timedelta

# Make results reproducible
random.seed(42)

# Organizations
entities = ["ENTITY_A", "ENTITY_B", "ENTITY_C"]

# Alert types
alert_types = [
    "Malware Detection",
    "Unauthorized Login",
    "Suspicious Network Traffic",
    "Phishing Alert",
    "Privilege Escalation"
]

# Severity levels
severities = ["Low", "Medium", "High", "Critical"]

# Sample investigation notes
investigation_notes = [
    "Detailed investigation performed and evidence collected",
    "Alert checked and verified",
    "No suspicious activity found",
    "Investigation completed successfully",
    "Issue resolved",
    "",
    "OK",
    "False positive"
]

records = []

# Generate 100 SOC cases
for i in range(1, 101):

    entity = random.choice(entities)

    created_at = datetime(2026, 11, 1) + timedelta(
        minutes=random.randint(0, 40000)
    )

    closure_seconds = random.choice([
        4, 7, 9, 30, 120, 300, 1800, 3600, 7200
    ])

    closed_at = created_at + timedelta(
        seconds=closure_seconds
    )

    record = {
        "case_id": f"SOC-{i:03d}",
        "entity_id": entity,
        "alert_type": random.choice(alert_types),
        "severity": random.choice(severities),
        "created_at": created_at,
        "closed_at": closed_at,
        "investigation_notes": random.choice(
            investigation_notes
        ),
        "escalation_status": random.choice(
            ["Yes", "No"]
        ),
        "asset_id": f"ASSET-{random.randint(1, 30):03d}",
        "telemetry_status": random.choice(
            ["Available", "Missing"]
        )
    }

    records.append(record)

# Convert records into DataFrame
df = pd.DataFrame(records)

# Save CSV file
df.to_csv(
    "data/sample/soc_cases.csv",
    index=False
)

print("SAT-SA dataset created successfully!")
print("Total SOC cases:", len(df))
print(df.head())
