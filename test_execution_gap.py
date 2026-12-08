
import pandas as pd

from modules.execution_gap import analyze_execution_gaps


# Load cleaned SOC records
df = pd.read_csv(
    "data/processed/cleaned_soc_cases.csv"
)

print("SOC records loaded:", len(df))


# Run execution gap analysis
findings = analyze_execution_gaps(df)


# Display results
print("\nEXECUTION GAP ANALYSIS")

if findings.empty:

    print("No execution gaps detected.")

else:

    print(findings.to_string(index=False))


# Save findings
findings.to_csv(
    "data/processed/execution_gap_findings.csv",
    index=False
)

print("\nTotal findings:", len(findings))

print("\nExecution gap analysis completed!")
