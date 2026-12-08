
import pandas as pd


# Rule 1: Detect rapid ticket closures
def detect_rapid_closures(df):

    df = df.copy()

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        errors="coerce"
    )

    df["closed_at"] = pd.to_datetime(
        df["closed_at"],
        errors="coerce"
    )

    df["closure_seconds"] = (
        df["closed_at"] - df["created_at"]
    ).dt.total_seconds()

    rapid_cases = df[
        (df["closure_seconds"] >= 0) &
        (df["closure_seconds"] < 10)
    ].copy()

    return rapid_cases


# Rule 2: Detect missing investigation notes
def detect_missing_investigation(df):

    df = df.copy()

    notes = df["investigation_notes"].fillna("")

    missing_cases = df[
        notes.astype(str).str.strip() == ""
    ].copy()

    return missing_cases


# Rule 3: Detect potentially superficial investigation
def detect_superficial_investigation(df):

    df = df.copy()

    generic_notes = [
        "ok",
        "done",
        "resolved",
        "checked",
        "issue resolved",
        "no suspicious activity found"
    ]

    notes = (
        df["investigation_notes"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    superficial_cases = df[
        notes.isin(generic_notes)
    ].copy()

    return superficial_cases


# Rule 4: Detect missing escalation in critical cases
def detect_missing_escalation(df):

    df = df.copy()

    missing_escalation = df[
        (
            df["severity"].str.lower() == "critical"
        ) &
        (
            df["escalation_status"].str.lower() == "no"
        )
    ].copy()

    return missing_escalation


# Main execution gap analysis
def analyze_execution_gaps(df):

    rapid = detect_rapid_closures(df)

    missing = detect_missing_investigation(df)

    superficial = detect_superficial_investigation(df)

    escalation = detect_missing_escalation(df)

    findings = []

    # Store rapid closure findings
    for _, row in rapid.iterrows():

        findings.append({
            "case_id": row["case_id"],
            "entity_id": row["entity_id"],
            "issue": "Rapid Closure",
            "evidence": str(round(row["closure_seconds"], 2))
                        + " seconds"
        })

    # Store missing investigation findings
    for _, row in missing.iterrows():

        findings.append({
            "case_id": row["case_id"],
            "entity_id": row["entity_id"],
            "issue": "Missing Investigation",
            "evidence": "Investigation notes are empty"
        })

    # Store superficial investigation findings
    for _, row in superficial.iterrows():

        findings.append({
            "case_id": row["case_id"],
            "entity_id": row["entity_id"],
            "issue": "Superficial Investigation",
            "evidence": str(row["investigation_notes"])
        })

    # Store missing escalation findings
    for _, row in escalation.iterrows():

        findings.append({
            "case_id": row["case_id"],
            "entity_id": row["entity_id"],
            "issue": "Missing Escalation",
            "evidence": "Critical case has no escalation record"
        })

    findings_df = pd.DataFrame(findings)

    return findings_df
