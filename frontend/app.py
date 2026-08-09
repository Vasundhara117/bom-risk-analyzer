import streamlit as st
import requests
import pandas as pd
import plotly.express as px


# ============================================================
# CONFIG
# ============================================================

BACKEND_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="BOM Guardian AI",
    page_icon="🛡️",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.hero {
    padding: 30px;
    border-radius: 15px;
    background: linear-gradient(
        135deg,
        #111827,
        #1e3a8a
    );
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    margin-bottom: 5px;
}

.hero p {
    font-size: 18px;
    color: #dbeafe;
}

.metric-card {
    padding: 20px;
    border-radius: 12px;
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    text-align: center;
}

.risk-high {
    color: #dc2626;
    font-weight: bold;
}

.risk-medium {
    color: #d97706;
    font-weight: bold;
}

.risk-low {
    color: #16a34a;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("🛡️ BOM Guardian AI")

    st.caption("BOM Risk Analyzer")

    st.divider()

    uploaded_file = st.file_uploader(
        "📤 Upload BOM CSV",
        type=["csv"]
    )

    st.divider()

    st.markdown("### System")

    st.success("Frontend Ready")

    st.info(
        "Upload your BOM CSV to analyze "
        "component risk and substitutes."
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
# WAIT FOR FILE
# ============================================================

if uploaded_file is None:

    st.info(
        "👈 Upload a BOM CSV from the sidebar to begin analysis."
    )

    st.markdown("### Expected CSV format")

    example = pd.DataFrame({
        "part_number": [
            "STM32F103C8",
            "STM32F103CBT6",
            "GD32F103CBT6"
        ],
        "manufacturer": [
            "STMicroelectronics",
            "STMicroelectronics",
            "GigaDevice"
        ],
        "quantity": [
            2,
            1,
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
# PREVIEW UPLOADED BOM
# ============================================================

st.subheader("📋 Uploaded BOM")

try:

    uploaded_file.seek(0)

    preview_df = pd.read_csv(uploaded_file)

    st.dataframe(
        preview_df,
        use_container_width=True,
        hide_index=True
    )

except Exception as e:

    st.error(f"Could not read CSV: {e}")

    st.stop()


# ============================================================
# ANALYZE BUTTON
# ============================================================

st.write("")

analyze_button = st.button(
    "🚀 Analyze BOM",
    type="primary",
    use_container_width=True
)


# ============================================================
# ANALYSIS
# ============================================================

if analyze_button:

    with st.spinner(
        "Analyzing BOM with AI and ML..."
    ):

        try:

            uploaded_file.seek(0)

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "text/csv"
                )
            }

            response = requests.post(
                f"{BACKEND_URL}/analyze",
                files=files,
                timeout=120
            )

            if response.status_code != 200:

                try:
                    error_detail = response.json().get(
                        "detail",
                        response.text
                    )
                except Exception:
                    error_detail = response.text

                st.error(
                    f"Backend Error ({response.status_code}): "
                    f"{error_detail}"
                )

                st.stop()

            result = response.json()

            st.session_state["analysis_result"] = result

        except requests.exceptions.ConnectionError:

            st.error(
                "❌ Could not connect to the FastAPI backend.\n\n"
                "Make sure your backend is running with:\n"
                "`uvicorn main:app --reload`"
            )

            st.stop()

        except requests.exceptions.Timeout:

            st.error(
                "⏳ Backend took too long to respond."
            )

            st.stop()

        except Exception as e:

            st.error(
                f"❌ Unexpected error: {e}"
            )

            st.stop()


# ============================================================
# DISPLAY RESULTS
# ============================================================

if "analysis_result" not in st.session_state:

    st.info(
        "Click **Analyze BOM** to start the analysis."
    )

    st.stop()


result = st.session_state["analysis_result"]

components = result.get(
    "risk_ranked_components",
    []
)

total_components = result.get(
    "total_components",
    len(components)
)


# ============================================================
# CALCULATE SUMMARY
# ============================================================

high_count = 0
medium_count = 0
low_count = 0

scores = []

for item in components:

    risk = item.get(
        "risk_analysis",
        {}
    )

    level = str(
        risk.get("level", "")
    ).upper()

    score = risk.get(
        "score",
        0
    )

    scores.append(score)

    if level == "HIGH":
        high_count += 1

    elif level == "MEDIUM":
        medium_count += 1

    elif level == "LOW":
        low_count += 1


if scores:

    average_risk = round(
        sum(scores) / len(scores),
        1
    )

    health_score = max(
        0,
        round(100 - average_risk)
    )

else:

    average_risk = 0
    health_score = 100


# ============================================================
# SUMMARY HEADER
# ============================================================

st.divider()

st.subheader("📊 BOM Risk Overview")


c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "📦 Components",
    total_components
)

c2.metric(
    "🔴 High Risk",
    high_count
)

c3.metric(
    "🟡 Medium Risk",
    medium_count
)

c4.metric(
    "🟢 Low Risk",
    low_count
)

c5.metric(
    "❤️ BOM Health",
    f"{health_score}/100"
)


# ============================================================
# HEALTH
# ============================================================

st.write("")

st.subheader("❤️ Overall BOM Health")

st.progress(
    health_score / 100
)

if health_score >= 85:

    st.success(
        "Excellent BOM Health"
    )

elif health_score >= 70:

    st.warning(
        "Moderate BOM Health"
    )

else:

    st.error(
        "Critical BOM Health"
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
# DASHBOARD TAB
# ============================================================

with dashboard_tab:

    st.subheader("📋 Component Risk Analysis")

    table_data = []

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

        table_data.append({
            "Component": component.get(
                "part_number",
                "-"
            ),

            "Category": component.get(
                "category",
                "-"
            ),

            "Criticality": component.get(
                "criticality",
                "-"
            ),

            "Risk Score": risk.get(
                "score",
                0
            ),

            "Risk Level": risk.get(
                "level",
                "-"
            ),

            "Suggested Substitute": recommendation.get(
                "part_number",
                "-"
            ),

            "Compatibility": (
                f"{recommendation.get('compatibility_percentage', 0)}%"
            )
        })

    table_df = pd.DataFrame(
        table_data
    )

    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------------
    # CHARTS
    # --------------------------------------------------------

    st.write("")

    chart_col1, chart_col2 = st.columns(2)


    with chart_col1:

        st.subheader(
            "📊 Risk Distribution"
        )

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

        if not risk_distribution.empty:

            fig = px.pie(
                risk_distribution,
                names="Risk Level",
                values="Components",
                hole=0.5
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


    with chart_col2:

        st.subheader(
            "📈 Component Risk Scores"
        )

        score_df = pd.DataFrame({
            "Component": [
                item.get(
                    "component",
                    {}
                ).get(
                    "part_number",
                    "-"
                )
                for item in components
            ],

            "Risk Score": [
                item.get(
                    "risk_analysis",
                    {}
                ).get(
                    "score",
                    0
                )
                for item in components
            ]
        })

        fig = px.bar(
            score_df,
            x="Component",
            y="Risk Score",
            text="Risk Score"
        )

        fig.update_yaxes(
            range=[0, 100]
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# RECOMMENDATIONS TAB
# ============================================================

with recommendation_tab:

    st.subheader(
        "🔄 Smart Substitute Recommendations"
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


        with st.expander(
            f"📦 {part_number}"
        ):

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Original",
                part_number
            )

            col2.metric(
                "Compatibility",
                f"{compatibility}%"
            )

            col3.metric(
                "Alternative",
                alternative or "None"
            )


            st.write("")

            if alternative:

                if compatibility == 100:

                    st.success(
                        f"🏆 {alternative_type}"
                    )

                elif compatibility >= 70:

                    st.warning(
                        f"⚠️ {alternative_type}"
                    )

                else:

                    st.error(
                        f"🔧 {alternative_type}"
                    )

                st.markdown(
                    f"**Why Recommended:** {reason}"
                )

            else:

                st.warning(
                    "No suitable substitute found."
                )


# ============================================================
# AI ANALYSIS TAB
# ============================================================

with ai_tab:

    st.subheader(
        "🤖 AI Component Analysis"
    )

    st.info(
        "AI explanations are generated using the risk analysis "
        "and substitute recommendation produced by the backend."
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

        risk_level = risk.get(
            "level",
            "Unknown"
        )


        with st.expander(
            f"🤖 {part_number} — {risk_level} ({risk_score}/100)"
        ):

            st.markdown(
                explanation
            )


# ============================================================
# REPORT TAB
# ============================================================

with report_tab:

    st.subheader(
        "📄 Executive BOM Report"
    )


    st.markdown(f"""
### BOM Health Score: {health_score}/100

The uploaded BOM contains **{total_components} components**.

| Metric | Count |
|---|---:|
| 🔴 High Risk | {high_count} |
| 🟡 Medium Risk | {medium_count} |
| 🟢 Low Risk | {low_count} |
| 📊 Average Risk | {average_risk} |
""")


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
"""
            )


    if not priority_found:

        st.success(
            "✅ No High-Risk Components Found."
        )


    # --------------------------------------------------------
    # DOWNLOAD REPORT
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "📥 Export Results"
    )

    csv_data = table_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download Risk Analysis CSV",
        data=csv_data,
        file_name="bom_risk_analysis.csv",
        mime="text/csv"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "🛡️ BOM Guardian AI • BOM Risk Analyzer • "
    "ML Risk Prediction + Substitute Recommendation"
)