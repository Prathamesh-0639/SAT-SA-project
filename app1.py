
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SAT-SA | SOC Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. FILE PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent

AUDIT_FILE = PROJECT_DIR / "data" / "processed" / "supervisory_audit_queue.csv"
ENTITY_FILE = PROJECT_DIR / "data" / "processed" / "entity_summary.csv"


# ==========================================
# 3. CUSTOM DARK THEME
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263449;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1;
}

[data-testid="stMetric"] {
    background-color: #172235;
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #38bdf8;
}

[data-testid="stMetricLabel"] {
    color: #cbd5e1;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton button:hover {
    background-color: #1d4ed8;
    color: white;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #263449;
    border-radius: 10px;
}

hr {
    border-color: #263449;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. DATA LOADING
# ==========================================

@st.cache_data
def load_data():

    audit_df = pd.read_csv(AUDIT_FILE)
    entity_df = pd.read_csv(ENTITY_FILE)

    return audit_df, entity_df


st.sidebar.title("🛡️ SAT-SA")

st.sidebar.caption(
    "SUPERVISORY ANALYTICS SYSTEM"
)

st.sidebar.divider()

if st.sidebar.button("🔄 Refresh Data", use_container_width=True):

    load_data.clear()
    st.rerun()


try:

    audit_df, entity_df = load_data()

except FileNotFoundError:

    st.error(
        "Required report files are missing. "
        "Run the supervisory engine first."
    )

    st.stop()

except Exception as error:

    st.error(f"Data loading error: {error}")
    st.stop()


# ==========================================
# 5. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.subheader("NAVIGATION")

page = st.sidebar.radio(
    "Select Module",
    [
        "Overview",
        "Risk Analytics",
        "Entity Analysis",
        "Audit Queue"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

st.sidebar.markdown("### SYSTEM STATUS")

st.sidebar.success("Dashboard Active")

st.sidebar.info("Mode: Offline Analytics")

st.sidebar.caption(
    "SAT-SA | Phase-I Prototype"
)


# ==========================================
# 6. MAIN HEADER
# ==========================================

st.markdown(
    "<h1>🛡️ SAT-SA Intelligence Center</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "Supervisory Analytics Tool for SOC Assessment"
)

st.caption(
    "Offline monitoring of SOC case execution, "
    "asset telemetry coverage and supervisory risks."
)

st.divider()


# ==========================================
# 7. COMMON METRICS
# ==========================================

total_findings = len(audit_df)

critical_count = (
    audit_df["risk_level"] == "Critical"
).sum()

high_count = (
    audit_df["risk_level"] == "High"
).sum()

medium_count = (
    audit_df["risk_level"] == "Medium"
).sum()

low_count = (
    audit_df["risk_level"] == "Low"
).sum()

total_entities = entity_df["entity_id"].nunique()


# ==========================================
# 8. OVERVIEW
# ==========================================

if page == "Overview":

    st.subheader("Executive Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Findings",
        total_findings
    )

    col2.metric(
        "Critical Risks",
        critical_count
    )

    col3.metric(
        "High Risks",
        high_count
    )

    col4.metric(
        "Entities Analyzed",
        total_entities
    )

    st.divider()

    st.subheader("Risk Distribution")

    risk_data = pd.DataFrame({
        "Risk Level": [
            "Critical", "High", "Medium", "Low"
        ],
        "Count": [
            critical_count,
            high_count,
            medium_count,
            low_count
        ]
    })

    risk_colors = {
        "Critical": "#ef4444",
        "High": "#f97316",
        "Medium": "#eab308",
        "Low": "#22c55e"
    }

    col1, col2 = st.columns(2)

    with col1:

        fig = px.pie(
            risk_data,
            names="Risk Level",
            values="Count",
            hole=0.55,
            color="Risk Level",
            color_discrete_map=risk_colors,
            title="Risk Level Breakdown"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1120",
            plot_bgcolor="#0b1120",
            font_color="#e5e7eb"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            risk_data,
            x="Risk Level",
            y="Count",
            color="Risk Level",
            text="Count",
            color_discrete_map=risk_colors,
            title="Risk Findings"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1120",
            plot_bgcolor="#0b1120"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    st.subheader("Finding Sources")

    source_data = (
        audit_df["source"]
        .value_counts()
        .reset_index()
    )

    source_data.columns = ["Source", "Count"]

    fig = px.bar(
        source_data,
        x="Source",
        y="Count",
        color="Source",
        text="Count",
        title="Execution Gap vs Negative Space"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1120",
        plot_bgcolor="#0b1120"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ==========================================
# 9. RISK ANALYTICS
# ==========================================

elif page == "Risk Analytics":

    st.subheader("📊 Risk Intelligence")

    risk_data = (
        audit_df["risk_level"]
        .value_counts()
        .reindex(
            ["Critical", "High", "Medium", "Low"],
            fill_value=0
        )
        .reset_index()
    )

    risk_data.columns = ["Risk Level", "Count"]

    fig = px.bar(
        risk_data,
        x="Risk Level",
        y="Count",
        color="Risk Level",
        text="Count",
        color_discrete_map={
            "Critical": "#ef4444",
            "High": "#f97316",
            "Medium": "#eab308",
            "Low": "#22c55e"
        },
        title="Risk Category Analysis"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1120",
        plot_bgcolor="#0b1120"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    st.subheader("Finding-wise Risk Scores")

    issue_data = (
        audit_df.groupby("finding")["risk_score"]
        .mean()
        .reset_index()
        .sort_values(
            "risk_score",
            ascending=False
        )
    )

    fig = px.bar(
        issue_data,
        x="finding",
        y="risk_score",
        text_auto=".1f",
        title="Average Risk Score by Finding"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0b1120",
        plot_bgcolor="#0b1120",
        yaxis_title="Average Risk Score"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Risk Summary")

    st.dataframe(
        risk_data,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 10. ENTITY ANALYSIS
# ==========================================

elif page == "Entity Analysis":

    st.subheader("🏢 Entity Intelligence")

    st.dataframe(
        entity_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            entity_df,
            x="entity_id",
            y="total_findings",
            color="entity_id",
            text="total_findings",
            title="Total Findings by Entity"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1120",
            plot_bgcolor="#0b1120"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with col2:

        fig = px.bar(
            entity_df,
            x="entity_id",
            y="average_risk",
            color="entity_id",
            text_auto=".2f",
            title="Average Risk by Entity"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0b1120",
            plot_bgcolor="#0b1120"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    selected_entity = st.selectbox(
        "Inspect Entity",
        entity_df["entity_id"].unique()
    )

    entity_findings = audit_df[
        audit_df["entity_id"] == selected_entity
    ]

    st.write(
        f"Findings for {selected_entity}: "
        f"{len(entity_findings)}"
    )

    st.dataframe(
        entity_findings,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 11. AUDIT QUEUE
# ==========================================

elif page == "Audit Queue":

    st.subheader("🔍 Supervisory Audit Queue")

    st.write(
        "Search, filter and inspect identified findings."
    )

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

    search_text = st.text_input(
        "Search by Case ID, Asset ID or Finding"
    )

    filtered_df = audit_df[
        audit_df["risk_level"].isin(selected_risks)
        & audit_df["entity_id"].isin(selected_entities)
        & audit_df["source"].isin(selected_sources)
    ].copy()

    if search_text.strip():

        searchable_columns = [
            "case_id",
            "asset_id",
            "finding",
            "entity_id"
        ]

        search_mask = pd.Series(
            False,
            index=filtered_df.index
        )

        for column in searchable_columns:

            search_mask |= (
                filtered_df[column]
                .fillna("")
                .astype(str)
                .str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            )

        filtered_df = filtered_df[search_mask]

    st.metric(
        "Matching Findings",
        len(filtered_df)
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download Audit Report",
        data=csv_data,
        file_name="SAT-SA_Audit_Report.csv",
        mime="text/csv"
    )

    st.divider()

    st.subheader("Evidence Investigation")

    if not filtered_df.empty:

        selected_index = st.selectbox(
            "Select Finding",
            filtered_df.index.tolist(),
            format_func=lambda index: (
                str(filtered_df.loc[index, "entity_id"])
                + " | "
                + str(filtered_df.loc[index, "finding"])
                + " | Risk: "
                + str(filtered_df.loc[index, "risk_score"])
            )
        )

        selected_row = filtered_df.loc[selected_index]

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Finding Information")

            st.write("**Finding:**", selected_row["finding"])

            st.write("**Entity:**", selected_row["entity_id"])

            st.write("**Case ID:**", selected_row["case_id"])

            st.write("**Asset ID:**", selected_row["asset_id"])

        with col2:

            st.markdown("### Risk Information")

            st.write("**Source:**", selected_row["source"])

            st.write("**Risk Score:**", selected_row["risk_score"])

            st.write("**Risk Level:**", selected_row["risk_level"])

        st.markdown("### Evidence")

        st.info(
            str(selected_row["evidence"])
        )

    else:

        st.warning(
            "No findings match your search."
        )


# ==========================================
# 12. FOOTER
# ==========================================

st.divider()

st.caption(
    "SAT-SA | Supervisory Analytics Tool for SOC Assessment"
)

st.caption(
    "Phase-I Academic Prototype | Offline Analytics"
)
