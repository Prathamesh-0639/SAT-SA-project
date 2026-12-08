
import pandas as pd
from pathlib import Path

from modules.execution_gap import analyze_execution_gaps
from modules.negative_space import detect_negative_space


# Project directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# Input files
CASE_FILE = PROJECT_DIR / "data" / "processed" / "cleaned_soc_cases.csv"
ASSET_FILE = PROJECT_DIR / "data" / "sample" / "asset_inventory.csv"
TELEMETRY_FILE = PROJECT_DIR / "data" / "sample" / "telemetry_records.csv"

# Output files
OUTPUT_DIR = PROJECT_DIR / "data" / "processed"


def calculate_execution_risk(issue):
    """
    Assign risk scores to execution gap findings.
    """

    risk_scores = {
        "Missing Escalation": 90,
        "Missing Investigation": 80,
        "Rapid Closure": 70,
        "Superficial Investigation": 60
    }

    return risk_scores.get(issue, 50)


def calculate_telemetry_risk(criticality):
    """
    Assign risk scores based on asset criticality.
    """

    risk_scores = {
        "Critical": 95,
        "High": 85,
        "Medium": 65,
        "Low": 40
    }

    return risk_scores.get(str(criticality).title(), 50)


def get_risk_level(score):
    """
    Convert numerical risk score into a risk category.
    """

    if score >= 85:
        return "Critical"
    elif score >= 70:
        return "High"
    elif score >= 50:
        return "Medium"
    else:
        return "Low"


def generate_supervisory_report():

    print("\n========== SAT-SA SUPERVISORY ENGINE ==========\n")

    # 1. Load case data
    print("Step 1: Loading SOC case data...")

    cases_df = pd.read_csv(CASE_FILE)

    print("SOC cases loaded:", len(cases_df))

    # 2. Detect execution gaps
    print("\nStep 2: Detecting execution gaps...")

    execution_df = analyze_execution_gaps(cases_df)

    if not execution_df.empty:

        execution_df["risk_score"] = execution_df["issue"].apply(
            calculate_execution_risk
        )

        execution_df["source"] = "Execution Gap"

        execution_df["asset_id"] = None

        execution_df["risk_level"] = execution_df["risk_score"].apply(
            get_risk_level
        )

        execution_df = execution_df.rename(
            columns={"issue": "finding"}
        )

    # 3. Detect negative space
    print("\nStep 3: Detecting missing telemetry...")

    negative_df = detect_negative_space(
        ASSET_FILE,
        TELEMETRY_FILE
    )

    if not negative_df.empty:

        negative_df["risk_score"] = negative_df["criticality"].apply(
            calculate_telemetry_risk
        )

        negative_df["source"] = "Negative Space"

        negative_df["case_id"] = None

        negative_df["evidence"] = (
            "Expected telemetry record not found for asset"
        )

    # 4. Combine both findings
    print("\nStep 4: Combining findings...")

    common_columns = [
        "case_id",
        "asset_id",
        "entity_id",
        "source",
        "finding",
        "risk_score",
        "risk_level",
        "evidence"
    ]

    execution_final = execution_df.reindex(
        columns=common_columns
    )

    negative_final = negative_df.reindex(
        columns=common_columns
    )

    audit_queue = pd.concat(
        [execution_final, negative_final],
        ignore_index=True
    )

    # 5. Sort by highest risk
    audit_queue = audit_queue.sort_values(
        by="risk_score",
        ascending=False
    ).reset_index(drop=True)

    # 6. Generate entity-wise summary
    entity_summary = audit_queue.groupby(
        "entity_id"
    ).agg(
        total_findings=("finding", "count"),
        average_risk=("risk_score", "mean"),
        highest_risk=("risk_score", "max")
    ).reset_index()

    # 7. Save reports
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    audit_queue.to_csv(
        OUTPUT_DIR / "supervisory_audit_queue.csv",
        index=False
    )

    entity_summary.to_csv(
        OUTPUT_DIR / "entity_summary.csv",
        index=False
    )

    # 8. Display results
    print("\n========== SUPERVISORY RESULTS ==========")

    print("\nTotal audit findings:", len(audit_queue))

    print("\nRisk-level summary:")
    print(audit_queue["risk_level"].value_counts())

    print("\nEntity-wise summary:")
    print(entity_summary.to_string(index=False))

    print("\nTop 10 high-priority findings:")
    print(audit_queue.head(10).to_string(index=False))

    print("\nReports saved successfully!")
    print("1. supervisory_audit_queue.csv")
    print("2. entity_summary.csv")

    return audit_queue, entity_summary


if __name__ == "__main__":
    generate_supervisory_report()
