
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# ----------------------------------------
# 1. PAGE CONFIGURATION
# ----------------------------------------

st.set_page_config(
    page_title="SAT-SA | SOC Analytics",
    page_icon="🛡️",
    layout="wide"
)


# ----------------------------------------
# 2. PROJECT FILE PATHS
# ----------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

AUDIT_FILE = (
    PROJECT_DIR / "data" / "processed"
    / "supervisory_audit_queue.csv"
)

ENTITY_FILE = (
    PROJECT_DIR / "data" / "processed"
    / "entity_summary.csv"
)


# ----------------------------------------
# 3. LOAD DATA
# ----------------------------------------

@st.cache_data
def load_data():

    audit_df = pd.read_csv(AUDIT_FILE)
    entity_df = pd.read_csv(ENTITY_FILE)

    return audit_df, entity_df


try:
    audit_df, entity_df = load_data()

except FileNotFoundError:
    st.error(
        "Required CSV files not found. "
        "Please run the supervisory engine first."
    )
    st.stop()

except Exception as error:
    st.error(f"Unable to load data: {error}")
    st.stop()


# ----------------------------------------
# 4. SIDEBAR
# ----------------------------------------

st.sidebar.title("🛡️ SAT-SA")

st.sidebar.write(
    "Supervisory Analytics Tool "
    "for SOC Assessment"
)

st.sidebar.divider()

st.sidebar.subheader("Dashboard Navigation")

page = st.sidebar.radio(
    "Select Dashboard Section",
    [
        "Overview",
        "Risk Analytics",
        "Entity Analysis",
        "Audit Queue"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Offline Supervisory Analytics System"
)


# ----------------------------------------
# 5. MAIN HEADER
# ----------------------------------------

st.title("🛡️ SAT-SA Dashboard")

st.write(
    "Supervisory Analytics Tool for "
    "Security Operations Center Assessment"
)

st.caption(
    "Offline analysis of SOC case execution, "
    "asset monitoring and supervisory risks."
)

st.divider()


# ----------------------------------------
# 6. OVERVIEW PAGE
# ----------------------------------------

if page == "Overview":

    st.subheader("System Overview")

    total_findings = len(audit_df)

    critical_count = len(
        audit_df[audit_df["risk_level"] == "Critical"]
    )

    high_count = len(
        audit_df[audit_df["risk_level"] == "High"]
    )

    total_entities = entity_df["entity_id"].nunique()

    # Metric cards

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Findings",
        total_findings
    )

    col2.metric(
        "Critical Findings",
        critical_count
    )

    col3.metric(
        "High Risk Findings",
        high_count
    )

    col4.metric(
        "Entities Analyzed",
        total_entities
    )

    st.divider()

    # Risk distribution

    st.subheader("Risk Distribution")

    risk_counts = (
        audit_df["risk_level"]
        .value_counts()
        .reindex(
            ["Critical", "High", "Medium", "Low"],
            fill_value=0
        )
        .reset_index()
    )

    risk_counts.columns = ["Risk Level", "Count"]

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            risk_counts,
            names="Risk Level",
            values="Count",
            title="Risk Level Distribution",
            hole=0.45
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            risk_counts,
            x="Risk Level",
            y="Count",
            title="Number of Findings by Risk",
            text="Count"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Source distribution

    st.subheader("Finding Sources")

    source_counts = (
        audit_df["source"]
        .value_counts()
        .reset_index()
    )

    source_counts.columns = ["Source", "Count"]

    fig = px.bar(
        source_counts,
        x="Source",
        y="Count",
        text="Count",
        title="Execution Gap vs Negative Space"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ----------------------------------------
# 7. RISK ANALYTICS PAGE
# ----------------------------------------

elif page == "Risk Analytics":

    st.subheader("Risk Analytics")

    risk_counts = (
        audit_df["risk_level"]
        .value_counts()
        .reset_index()
    )

    risk_counts.columns = ["Risk Level", "Count"]

    fig = px.bar(
        risk_counts,
        x="Risk Level",
        y="Count",
        color="Risk Level",
        text="Count",
        title="Risk Category Analysis"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Average Risk Score by Finding Type")

    issue_risk = (
        audit_df.groupby("finding")["risk_score"]
        .mean()
        .reset_index()
        .sort_values("risk_score", ascending=False)
    )

    fig = px.bar(
        issue_risk,
        x="finding",
        y="risk_score",
        text_auto=".1f",
        title="Average Risk Score"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Finding Source Summary")

    source_summary = (
        audit_df.groupby("source")
        .agg(
            total_findings=("finding", "count"),
            average_risk=("risk_score", "mean")
        )
        .reset_index()
    )

    st.dataframe(
        source_summary,
        use_container_width=True,
        hide_index=True
    )


# ----------------------------------------
# 8. ENTITY ANALYSIS PAGE
# ----------------------------------------

elif page == "Entity Analysis":

    st.subheader("Entity-wise Supervisory Analysis")

    st.write(
        "Compare supervisory findings across "
        "different SOC entities."
    )

    st.dataframe(
        entity_df,
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        entity_df,
        x="entity_id",
        y="total_findings",
        color="entity_id",
        text="total_findings",
        title="Total Findings by Entity"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    fig = px.bar(
        entity_df,
        x="entity_id",
        y="average_risk",
        color="entity_id",
        text_auto=".2f",
        title="Average Risk Score by Entity"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ----------------------------------------
# 9. AUDIT QUEUE PAGE
# ----------------------------------------

elif page == "Audit Queue":

    st.subheader("Supervisory Audit Queue")

    st.write(
        "Search and filter findings based on "
        "risk level, entity and finding source."
    )

    # Filters

    col1, col2, col3 = st.columns(3)

    risk_options = sorted(
        audit_df["risk_level"].dropna().unique()
    )

    entity_options = sorted(
        audit_df["entity_id"].dropna().unique()
    )

    source_options = sorted(
        audit_df["source"].dropna().unique()
    )

    with col1:

        selected_risks = st.multiselect(
            "Risk Level",
            risk_options,
            default=risk_options
        )

    with col2:

        selected_entities = st.multiselect(
            "Entity",
            entity_options,
            default=entity_options
        )

    with col3:

        selected_sources = st.multiselect(
            "Finding Source",
            source_options,
            default=source_options
        )

    # Apply filters

    filtered_df = audit_df[
        audit_df["risk_level"].isin(selected_risks)
        & audit_df["entity_id"].isin(selected_entities)
        & audit_df["source"].isin(selected_sources)
    ].copy()

    st.write(
        f"Showing {len(filtered_df)} findings"
    )

    # Display audit table

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # Evidence details

    st.subheader("Finding Evidence Details")

    if not filtered_df.empty:

        selected_index = st.selectbox(
            "Select a finding",
            filtered_df.index.tolist(),
            format_func=lambda index: (
                f"{filtered_df.loc[index, 'entity_id']} | "
                f"{filtered_df.loc[index, 'finding']} | "
                f"Risk: {filtered_df.loc[index, 'risk_score']}"
            )
        )

        selected_row = filtered_df.loc[selected_index]

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Finding:**", selected_row["finding"])

            st.write("**Entity:**", selected_row["entity_id"])

            st.write("**Risk Level:**", selected_row["risk_level"])

            st.write("**Risk Score:**", selected_row["risk_score"])

        with col2:

            st.write("**Case ID:**", selected_row["case_id"])

            st.write("**Asset ID:**", selected_row["asset_id"])

            st.write("**Source:**", selected_row["source"])

        st.write("**Evidence:**")

        st.info(
            str(selected_row["evidence"])
        )

    else:

        st.warning(
            "No findings match the selected filters."
        )


# ----------------------------------------
# 10. FOOTER
# ----------------------------------------

st.divider()

st.caption(
    "SAT-SA | Supervisory Analytics Tool "
    "for SOC Assessment | Phase-I Prototype"
)
