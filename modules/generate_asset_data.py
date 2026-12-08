
import pandas as pd
import random
from datetime import datetime, timedelta

random.seed(42)

entities = ["ENTITY_A", "ENTITY_B", "ENTITY_C"]

# Generate asset inventory
assets = []

for i in range(1, 31):

    asset = {
        "asset_id": f"ASSET-{i:03d}",
        "entity_id": random.choice(entities),
        "asset_name": f"SERVER-{i:03d}",
        "criticality": random.choice(
            ["Low", "Medium", "High", "Critical"]
        ),
        "expected_telemetry_feed": "System Logs"
    }

    assets.append(asset)

asset_df = pd.DataFrame(assets)

asset_df.to_csv(
    "data/sample/asset_inventory.csv",
    index=False
)

# Generate received telemetry records
telemetry = []

for i in range(1, 31):

    # Some assets have missing telemetry
    if random.random() < 0.25:
        continue

    record = {
        "asset_id": f"ASSET-{i:03d}",
        "telemetry_feed": "System Logs",
        "last_received_at": (
            datetime(2026, 12, 1) -
            timedelta(hours=random.randint(1, 48))
        )
    }

    telemetry.append(record)

telemetry_df = pd.DataFrame(telemetry)

telemetry_df.to_csv(
    "data/sample/telemetry_records.csv",
    index=False
)

print("Asset inventory created:", len(asset_df))
print("Telemetry records created:", len(telemetry_df))
print("Asset datasets generated successfully!")
