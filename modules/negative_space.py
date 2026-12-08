
import pandas as pd


def detect_negative_space(
    asset_file,
    telemetry_file
):

    # Read asset inventory
    assets = pd.read_csv(asset_file)

    # Read actual telemetry records
    telemetry = pd.read_csv(telemetry_file)

    # Compare expected assets with received telemetry
    result = assets.merge(
        telemetry,
        left_on="asset_id",
        right_on="asset_id",
        how="left",
        indicator=True
    )

    # Identify assets without telemetry
    missing = result[
        result["_merge"] == "left_only"
    ].copy()

    # Add detection reason
    missing["finding"] = "Missing Telemetry"

    # Identify critical unmonitored assets
    missing["risk_level"] = missing[
        "criticality"
    ].apply(
        lambda value:
        "Critical" if str(value).lower() == "critical"
        else "High" if str(value).lower() == "high"
        else "Medium" if str(value).lower() == "medium"
        else "Low"
    )

    # Select useful output columns
    findings = missing[
        [
            "asset_id",
            "entity_id",
            "asset_name",
            "criticality",
            "expected_telemetry_feed",
            "finding",
            "risk_level"
        ]
    ]

    return findings
