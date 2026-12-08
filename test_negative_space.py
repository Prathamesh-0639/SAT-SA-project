
from modules.negative_space import detect_negative_space

findings = detect_negative_space(
    "data/sample/asset_inventory.csv",
    "data/sample/telemetry_records.csv"
)

print("\nSAT-SA NEGATIVE SPACE ANALYSIS")

print(findings.to_string(index=False))

print("\nTotal missing telemetry assets:", len(findings))

findings.to_csv(
    "data/processed/negative_space_findings.csv",
    index=False
)

print("\nNegative space analysis completed!")
