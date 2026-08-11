import streamlit as st
import requests
import pandas as pd
import plotly.express as px


# ============================================================
# CONFIGURATION
# ============================================================

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="BOM Guardian AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

/* Hero */
.hero {
    padding: 32px;
    border-radius: 18px;
    background: linear-gradient(135deg, #111827, #1e3a8a);
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 44px;
    font-weight: 800;
    margin-bottom: 5px;
}

.hero p {
    font-size: 18px;
    color: #dbeafe;
    margin-bottom: 0;
}

/* Section headings */
.section-title {
    font-size: 28px;
    font-weight: 750;
}

/* Priority cards */
.priority-card {
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
    background: #f8fafc;
    margin-bottom: 10px;
}

/* Footer */
.footer {
    text-align: center;
    color: #94a3b8;
    padding: 30px 0 10px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🛡️ BOM Guardian AI")

    st.caption(
        "AI-powered BOM risk and "
        "component intelligence"
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "📤 Upload BOM CSV",
        type=["csv"],
        help="Upload a CSV containing your electronic components."
    )

    st.divider()

    st.subheader("⚙️ System")

    try:

        response = requests.get(
            f"{BACKEND_URL}/",
            timeout=3
        )

        if response.status_code == 200:
            st.success("🟢 Backend Online")
        else:
            st.warning("🟡 Backend Responding")

    except requests.exceptions.RequestException:

        st.error("🔴 Backend Offline")

        st.caption(
            "Start FastAPI with:"
        )

        st.code(
            "uvicorn app:app --reload",
            language="powershell"
        )

    st.divider()

    st.subheader("ℹ️ About")

    st.caption(
        "BOM Guardian analyzes electronic components "
        "for procurement risk, identifies high-risk "
        "parts and recommends potential substitutes."
    )

    st.divider()

    st.caption(
        "AI Domain-X Challenge 2026"
    )


# ============================================================
# HERO
# ============================================================

st.markdown("""
<div class="hero">

<h1>🛡️ BOM Guardian AI</h1>

<p>
AI-powered Bill of Materials risk analysis,
component risk prediction and substitute recommendation.
</p>

</div>
""", unsafe_allow_html=True)


# ============================================================
# UPLOAD SECTION
# ============================================================

st.header("📤 Upload Bill of Materials")

st.write(
    "Upload your electronic component BOM to identify "
    "procurement risks and potential alternatives."
)


# ============================================================
# WAIT FOR FILE
# ============================================================

if uploaded_file is None:

    st.info(
        "👈 Upload a BOM CSV from the sidebar to begin."
    )

    st.subheader("Expected BOM Format")

    example = pd.DataFrame({
        "part_number": [
            "STM32F103C8",
            "LM7805",
            "ESP32-WROOM"
        ],
        "manufacturer": [
            "STMicroelectronics",
            "Texas Instruments",
            "Espressif"
        ],
        "quantity": [
            2,
            5,
            3
        ]
    })

    st.dataframe(
        example,
        use_container_width=True,
        hide_index=True
    )

    st.stop()


# ============================================================
# SAVE FILE INFO
# ============================================================

st.session_state.uploaded_filename = uploaded_file.name


# ============================================================
# BOM PREVIEW
# ============================================================

try:

    uploaded_file.seek(0)

    preview_df = pd.read_csv(
        uploaded_file
    )

    st.success(
        f"✓ Uploaded: **{uploaded_file.name}**"
    )

    st.subheader("📋 BOM Preview")

    preview_col1, preview_col2 = st.columns(
        [4, 1]
    )

    with preview_col1:

        st.dataframe(
            preview_df.head(10),
            use_container_width=True,
            hide_index=True
        )

    with preview_col2:

        st.metric(
            "Components",
            len(preview_df)
        )

        st.metric(
            "Columns",
            len(preview_df.columns)
        )

        st.caption(
            "Showing first 10 rows."
        )

except Exception as e:

    st.error(
        f"Could not read BOM CSV: {e}"
    )

    st.stop()


# ============================================================
# ANALYZE BUTTON
# ============================================================

st.divider()

analyze_button = st.button(
    "🚀 Analyze BOM",
    type="primary",
    use_container_width=True
)


# ============================================================
# ANALYSIS REQUEST
# ============================================================

if analyze_button:

    with st.status(
        "🤖 Analyzing BOM...",
        expanded=True
    ) as status:

        try:

            uploaded_file.seek(0)

            st.write(
                "📋 Parsing BOM..."
            )

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "text/csv"
                )
            }

            st.write(
                "🧠 Running ML risk prediction..."
            )

            response = requests.post(
                f"{BACKEND_URL}/analyze",
                files=files,
                timeout=300
            )

            if response.status_code == 200:

                st.write(
                    "🔄 Evaluating substitute components..."
                )

                result = response.json()

                st.write(
                    "🤖 Generating AI risk explanations..."
                )

                st.session_state.analysis_result = result

                status.update(
                    label="✅ BOM analysis complete!",
                    state="complete",
                    expanded=False
                )

                st.success(
                    "Analysis completed successfully."
                )

            else:

                try:

                    error_detail = response.json().get(
                        "detail",
                        response.text
                    )

                except Exception:

                    error_detail = response.text

                status.update(
                    label="❌ Analysis failed",
                    state="error",
                    expanded=True
                )

                st.error(
                    f"Backend Error "
                    f"({response.status_code}): "
                    f"{error_detail}"
                )

        except requests.exceptions.ConnectionError:

            status.update(
                label="🔴 Backend unavailable",
                state="error",
                expanded=True
            )

            st.error(
                "Could not connect to FastAPI."
            )

            st.code(
                "uvicorn app:app --reload",
                language="powershell"
            )

        except requests.exceptions.Timeout:

            status.update(
                label="⏱️ Analysis timed out",
                state="error",
                expanded=True
            )

            st.error(
                "Backend took longer than 5 minutes."
            )

        except Exception as e:

            status.update(
                label="❌ Unexpected error",
                state="error",
                expanded=True
            )

            st.error(
                f"Unexpected error: {e}"
            )


# ============================================================
# GET RESULT
# ============================================================

result = st.session_state.get(
    "analysis_result"
)

if result is None:

    st.stop()


# ============================================================
# EXTRACT COMPONENT DATA
# ============================================================

components = result.get(
    "risk_ranked_components",
    []
)

total_components = result.get(
    "total_components",
    len(components)
)


# ============================================================
# PREPARE TABLE
# ============================================================

prepared_rows = []

for item in components:

    component = item.get(
        "component",
        {}
    )

    risk = item.get(
        "risk_analysis",
        {}
    )

    recommendation = item.get(
        "substitute_recommendation",
        {}
    )

    prepared_rows.append({

        "Part Number":
            component.get(
                "part_number",
                "Unknown"
            ),

        "Category":
            component.get(
                "category",
                "Unknown"
            ),

        "Criticality":
            component.get(
                "criticality",
                "Unknown"
            ),

        "Risk Score":
            risk.get(
                "score",
                0
            ),

        "Risk Level":
            risk.get(
                "level",
                "Unknown"
            ),

        "Substitute":
            recommendation.get(
                "part_number",
                "-"
            ),

        "Compatibility":
            recommendation.get(
                "compatibility_percentage",
                0
            )
    })


analysis_df = pd.DataFrame(
    prepared_rows
)


if analysis_df.empty:

    st.warning(
        "Backend returned no component results."
    )

    st.stop()


# ============================================================
# RISK COUNTS
# ============================================================

analysis_df["Risk Score"] = pd.to_numeric(
    analysis_df["Risk Score"],
    errors="coerce"
).fillna(0)

high_count = int(
    (
        analysis_df["Risk Level"]
        .astype(str)
        .str.upper()
        == "HIGH"
    ).sum()
)

medium_count = int(
    (
        analysis_df["Risk Level"]
        .astype(str)
        .str.upper()
        == "MEDIUM"
    ).sum()
)

low_count = int(
    (
        analysis_df["Risk Level"]
        .astype(str)
        .str.upper()
        == "LOW"
    ).sum()
)


# ============================================================
# HEALTH SCORE
# ============================================================

average_risk = round(
    analysis_df["Risk Score"].mean(),
    1
)

health_score = max(
    0,
    min(
        100,
        round(100 - average_risk)
    )
)


if health_score >= 80:

    health_label = "HEALTHY"
    health_icon = "🟢"

elif health_score >= 60:

    health_label = "MODERATE"
    health_icon = "🟡"

else:

    health_label = "AT RISK"
    health_icon = "🔴"


# ============================================================
# EXECUTIVE OVERVIEW
# ============================================================

st.divider()

st.header("📊 BOM Risk Overview")

st.caption(
    f"Analysis results for "
    f"**{st.session_state.uploaded_filename}**"
)


c1, c2, c3, c4, c5 = st.columns(5)


with c1:
    st.metric(
        "📦 Components",
        total_components
    )


with c2:
    st.metric(
        "🔴 High Risk",
        high_count
    )


with c3:
    st.metric(
        "🟡 Medium Risk",
        medium_count
    )


with c4:
    st.metric(
        "🟢 Low Risk",
        low_count
    )


with c5:
    st.metric(
        f"{health_icon} BOM Health",
        f"{health_score}/100"
    )


# ============================================================
# TABS
# ============================================================

dashboard_tab, recommendation_tab, ai_tab, report_tab = st.tabs(
    [
        "📊 Dashboard",
        "🔄 Recommendations",
        "🤖 AI Analysis",
        "📄 Report"
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

with dashboard_tab:

    # --------------------------------------------------------
    # HEALTH
    # --------------------------------------------------------

    st.subheader("❤️ Overall BOM Health")

    health_col1, health_col2 = st.columns(
        [1, 3]
    )

    with health_col1:

        st.metric(
            "Health Score",
            f"{health_score}/100"
        )

        st.write(
            f"{health_icon} **{health_label}**"
        )

    with health_col2:

        st.progress(
            health_score / 100
        )

        if health_score >= 80:

            st.success(
                "The BOM has a strong overall procurement risk profile."
            )

        elif health_score >= 60:

            st.warning(
                "The BOM contains moderate procurement risks."
            )

        else:

            st.error(
                "The BOM contains significant procurement risks."
            )


    st.divider()


    # --------------------------------------------------------
    # CHARTS
    # --------------------------------------------------------

    st.subheader("📈 Risk Profile")

    chart_col1, chart_col2 = st.columns(2)


    with chart_col1:

        risk_distribution = pd.DataFrame({

            "Risk Level": [
                "High",
                "Medium",
                "Low"
            ],

            "Components": [
                high_count,
                medium_count,
                low_count
            ]
        })

        risk_distribution = risk_distribution[
            risk_distribution["Components"] > 0
        ]

        fig_pie = px.pie(
            risk_distribution,
            names="Risk Level",
            values="Components",
            hole=0.5,
            title="Risk Distribution"
        )

        st.plotly_chart(
            fig_pie,
            use_container_width=True
        )


    with chart_col2:

        score_df = analysis_df[
            [
                "Part Number",
                "Risk Score"
            ]
        ].sort_values(
            "Risk Score",
            ascending=False
        )

        fig_bar = px.bar(
            score_df,
            x="Part Number",
            y="Risk Score",
            text="Risk Score",
            title="Component Risk Scores"
        )

        fig_bar.update_yaxes(
            range=[0, 100]
        )

        fig_bar.update_traces(
            textposition="outside"
        )

        st.plotly_chart(
            fig_bar,
            use_container_width=True
        )


    # --------------------------------------------------------
    # TOP RISKS
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "🚨 Top Components Requiring Attention"
    )

    top_risks = (
        analysis_df
        .sort_values(
            "Risk Score",
            ascending=False
        )
        .head(5)
    )


    for rank, (_, row) in enumerate(
        top_risks.iterrows(),
        start=1
    ):

        level = str(
            row["Risk Level"]
        ).upper()

        if level == "HIGH":
            icon = "🔴"
        elif level == "MEDIUM":
            icon = "🟡"
        else:
            icon = "🟢"

        col1, col2, col3, col4 = st.columns(
            [0.5, 3, 2, 2]
        )

        with col1:
            st.write(f"**{rank}**")

        with col2:

            st.write(
                f"{icon} **{row['Part Number']}**"
            )

            st.caption(
                str(row["Category"])
            )

        with col3:

            st.write(
                f"**Risk:** {level}"
            )

        with col4:

            st.write(
                f"**Score:** "
                f"{row['Risk Score']:.0f}/100"
            )


    # --------------------------------------------------------
    # COMPONENT EXPLORER
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "🔍 Component Explorer"
    )

    st.write(
        "Search and filter individual components."
    )

    filter_col1, filter_col2, filter_col3 = st.columns(
        [2, 1, 1]
    )


    with filter_col1:

        search_term = st.text_input(
            "Search component",
            placeholder="Enter part number..."
        )


    with filter_col2:

        selected_risk = st.selectbox(
            "Risk Level",
            [
                "ALL",
                "HIGH",
                "MEDIUM",
                "LOW"
            ]
        )


    with filter_col3:

        categories = sorted(
            analysis_df["Category"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_category = st.selectbox(
            "Category",
            ["ALL"] + categories
        )


    filtered_df = analysis_df.copy()


    if search_term:

        filtered_df = filtered_df[
            filtered_df["Part Number"]
            .astype(str)
            .str.contains(
                search_term,
                case=False,
                na=False
            )
        ]


    if selected_risk != "ALL":

        filtered_df = filtered_df[
            filtered_df["Risk Level"]
            .astype(str)
            .str.upper()
            == selected_risk
        ]


    if selected_category != "ALL":

        filtered_df = filtered_df[
            filtered_df["Category"]
            .astype(str)
            == selected_category
        ]


    st.caption(
        f"Showing **{len(filtered_df)}** component(s)."
    )


    display_df = filtered_df.copy()

    if not display_df.empty:

        st.dataframe(
            display_df[
                [
                    "Part Number",
                    "Category",
                    "Criticality",
                    "Risk Score",
                    "Risk Level",
                    "Substitute",
                    "Compatibility"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No components match the selected filters."
        )


# ============================================================
# RECOMMENDATIONS
# ============================================================

with recommendation_tab:

    st.subheader(
        "🔄 Smart Substitute Recommendations"
    )

    st.write(
        "Potential alternatives identified by the "
        "component recommendation engine."
    )


    for item in components:

        component = item.get(
            "component",
            {}
        )

        recommendation = item.get(
            "substitute_recommendation",
            {}
        )

        risk = item.get(
            "risk_analysis",
            {}
        )

        part_number = component.get(
            "part_number",
            "Unknown"
        )

        alternative = recommendation.get(
            "part_number"
        )

        compatibility = recommendation.get(
            "compatibility_percentage",
            0
        )

        alternative_type = recommendation.get(
            "alternative_type",
            "Unknown"
        )

        reason = recommendation.get(
            "reason",
            "No reason provided."
        )

        risk_level = str(
            risk.get(
                "level",
                "Unknown"
            )
        ).upper()


        with st.expander(
            f"{'🔴' if risk_level == 'HIGH' else '🟡' if risk_level == 'MEDIUM' else '🟢'} "
            f"{part_number} — {risk_level}"
        ):

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Original",
                    part_number
                )

            with col2:

                st.metric(
                    "Compatibility",
                    f"{compatibility}%"
                )

            with col3:

                st.metric(
                    "Alternative",
                    alternative or "None"
                )


            if alternative:

                st.progress(
                    min(
                        100,
                        max(
                            0,
                            int(float(compatibility))
                        )
                    ) / 100
                )

                st.write(
                    f"**Alternative Type:** "
                    f"{alternative_type}"
                )

                st.write(
                    f"**Why Recommended:** {reason}"
                )

            else:

                st.warning(
                    "No suitable substitute was found."
                )


# ============================================================
# AI ANALYSIS
# ============================================================

with ai_tab:

    st.subheader(
        "🤖 AI Component Analysis"
    )

    st.info(
        "The AI explanation interprets the risk analysis "
        "and recommendation results for each component."
    )


    for item in components:

        component = item.get(
            "component",
            {}
        )

        risk = item.get(
            "risk_analysis",
            {}
        )

        explanation = item.get(
            "ai_explanation",
            ""
        )

        part_number = component.get(
            "part_number",
            "Unknown"
        )

        risk_score = risk.get(
            "score",
            0
        )

        risk_level = str(
            risk.get(
                "level",
                "Unknown"
            )
        ).upper()

        factors = risk.get(
            "factors",
            {}
        )


        icon = (
            "🔴"
            if risk_level == "HIGH"
            else "🟡"
            if risk_level == "MEDIUM"
            else "🟢"
        )


        with st.expander(
            f"{icon} {part_number} — "
            f"{risk_level} "
            f"({risk_score}/100)"
        ):

            score_col1, score_col2 = st.columns(
                [1, 3]
            )


            with score_col1:

                st.metric(
                    "Risk Score",
                    f"{risk_score}/100"
                )

                st.write(
                    f"**Risk Level:** "
                    f"{icon} {risk_level}"
                )


            with score_col2:

                st.write(
                    "**Risk Severity**"
                )

                try:

                    score_value = int(
                        float(risk_score)
                    )

                except (
                    ValueError,
                    TypeError
                ):

                    score_value = 0

                score_value = max(
                    0,
                    min(
                        100,
                        score_value
                    )
                )

                st.progress(
                    score_value / 100
                )


            # ------------------------------------------------
            # RISK FACTORS
            # ------------------------------------------------

            if factors:

                st.divider()

                st.subheader(
                    "📌 Risk Factor Breakdown"
                )

                factor_cols = st.columns(
                    len(factors)
                )

                for index, (
                    factor_name,
                    factor_value
                ) in enumerate(
                    factors.items()
                ):

                    display_name = (
                        str(factor_name)
                        .replace("_", " ")
                        .title()
                    )

                    with factor_cols[index]:

                        st.metric(
                            display_name,
                            factor_value
                        )


            # ------------------------------------------------
            # AI EXPLANATION
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "🧠 Why Is This Component Risky?"
            )

            if explanation:

                st.markdown(
                    explanation
                )

            else:

                st.info(
                    "No AI explanation returned."
                )


# ============================================================
# REPORT
# ============================================================

with report_tab:

    st.subheader(
        "📄 Executive BOM Risk Report"
    )

    st.markdown(
        f"""
### BOM Health Score: {health_score}/100

**{st.session_state.uploaded_filename}** contains
**{total_components} components**.

| Metric | Count |
|---|---:|
| 🔴 High Risk | {high_count} |
| 🟡 Medium Risk | {medium_count} |
| 🟢 Low Risk | {low_count} |
| 📊 Average Risk | {average_risk} |
"""
    )


    st.divider()

    st.subheader(
        "🚨 Priority Components"
    )

    priority_found = False


    for item in components:

        component = item.get(
            "component",
            {}
        )

        risk = item.get(
            "risk_analysis",
            {}
        )

        recommendation = item.get(
            "substitute_recommendation",
            {}
        )

        level = str(
            risk.get(
                "level",
                ""
            )
        ).upper()


        if level == "HIGH":

            priority_found = True

            st.error(
                f"""
**{component.get('part_number', 'Unknown')}**

Risk Score: **{risk.get('score', 0)}/100**

Suggested Substitute:
**{recommendation.get('part_number', 'None')}**

Compatibility:
**{recommendation.get('compatibility_percentage', 0)}%**
"""
            )


    if not priority_found:

        st.success(
            "✅ No high-risk components detected."
        )


    # --------------------------------------------------------
    # EXPORT
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "📥 Export Analysis"
    )


    export_rows = []


    for item in components:

        component = item.get(
            "component",
            {}
        )

        risk = item.get(
            "risk_analysis",
            {}
        )

        recommendation = item.get(
            "substitute_recommendation",
            {}
        )


        export_rows.append({

            "Part Number":
                component.get(
                    "part_number"
                ),

            "Category":
                component.get(
                    "category"
                ),

            "Criticality":
                component.get(
                    "criticality"
                ),

            "Risk Score":
                risk.get(
                    "score"
                ),

            "Risk Level":
                risk.get(
                    "level"
                ),

            "Suggested Substitute":
                recommendation.get(
                    "part_number"
                ),

            "Compatibility %":
                recommendation.get(
                    "compatibility_percentage"
                ),

            "Alternative Type":
                recommendation.get(
                    "alternative_type"
                ),

            "Recommendation Reason":
                recommendation.get(
                    "reason"
                )
        })


    export_df = pd.DataFrame(
        export_rows
    )


    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8")


    col1, col2 = st.columns(2)


    with col1:

        st.download_button(
            label="📥 Download Risk Analysis CSV",
            data=csv_data,
            file_name="bom_risk_analysis.csv",
            mime="text/csv",
            use_container_width=True
        )


    with col2:

        st.download_button(
            label="📥 Download Raw JSON",
            data=__import__("json").dumps(
                result,
                indent=2
            ),
            file_name="bom_risk_analysis.json",
            mime="application/json",
            use_container_width=True
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        🛡️ BOM Guardian AI • AI Domain-X Challenge 2026
        <br>
        ML Risk Prediction • Substitute Recommendation • AI Explanation
    </div>
    """,
    unsafe_allow_html=True
)