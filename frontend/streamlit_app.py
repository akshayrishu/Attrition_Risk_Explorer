"""
frontend/streamlit_app.py
Enterprise HR AI — Workforce Intelligence Dashboard (Streamlit)

Run from project root:
    py -3.13 -m streamlit run frontend/streamlit_app.py

Layout:
    Sidebar  — navigation tabs
    Tab 1    — Executive Overview (KPI cards + charts)
    Tab 2    — Attrition Risk Explorer (full employee table + predict form)
    Tab 3    — Skill Gap Analysis (org-wide gaps + employee drill-down)
    Tab 4    — Learning Recommendations
"""
import os
import sys
import warnings
warnings.filterwarnings("ignore")

# Add project root to sys.path so app modules are importable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pandas as pd
import numpy as np
import streamlit as st
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Enterprise HR AI",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Premium dark glassmorphism theme */
:root {
    --primary: #6C63FF;
    --accent:  #FF6584;
    --success: #43D9A0;
    --warning: #FFB347;
    --danger:  #FF5C5C;
    --bg:      #0D0E1A;
    --card:    rgba(255,255,255,0.04);
    --border:  rgba(255,255,255,0.08);
    --text:    #E8EAED;
    --muted:   #9AA0B8;
}
.stApp { background: linear-gradient(135deg, #0D0E1A 0%, #12142B 50%, #0D0E1A 100%); }

/* KPI Cards */
.kpi-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    backdrop-filter: blur(12px);
    transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-card:hover { transform: translateY(-2px); box-shadow: 0 8px 32px rgba(108,99,255,0.15); }
.kpi-value { font-size: 2.6rem; font-weight: 700; margin: 8px 0; color: var(--primary); }
.kpi-label { color: var(--muted); font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.08em; }

/* Risk badges */
.risk-high   { color: #FF5C5C; font-weight: 700; }
.risk-medium { color: #FFB347; font-weight: 700; }
.risk-low    { color: #43D9A0; font-weight: 700; }

/* Section headers */
h2, h3 { color: #E8EAED !important; }
.section-tag {
    display: inline-block; background: var(--primary);
    color: white; padding: 2px 12px; border-radius: 20px;
    font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.1em;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)


# ─── Data Loading (cached) ────────────────────────────────────────────────────
from app.utils.config import (
    EMPLOYEE_INTELLIGENCE_PATH, ORG_SKILL_GAPS_PATH,
    EMP_RECOMMENDATIONS_PATH, MODELS_V1_DIR
)


@st.cache_data(ttl=300)
def load_intelligence():
    if EMPLOYEE_INTELLIGENCE_PATH.exists():
        return pd.read_csv(EMPLOYEE_INTELLIGENCE_PATH)
    return pd.DataFrame()


@st.cache_data(ttl=300)
def load_org_gaps():
    if ORG_SKILL_GAPS_PATH.exists():
        return pd.read_csv(ORG_SKILL_GAPS_PATH)
    return pd.DataFrame()


@st.cache_data(ttl=300)
def load_recommendations():
    if EMP_RECOMMENDATIONS_PATH.exists():
        return pd.read_csv(EMP_RECOMMENDATIONS_PATH)
    return pd.DataFrame()


intel_df = load_intelligence()
gaps_df  = load_org_gaps()
recs_df  = load_recommendations()

data_ready = len(intel_df) > 0


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏢 Enterprise HR AI")
    st.markdown("*Workforce Intelligence Platform*")
    st.divider()
    tab_selection = st.radio(
        "Navigate to",
        ["📊 Executive Overview", "⚠️ Attrition Risk", "🎯 Skill Gaps", "📚 Learning Plans"],
        label_visibility="collapsed"
    )
    st.divider()
    if data_ready:
        st.success(f"✅ Data ready — {len(intel_df):,} employees")
    else:
        st.warning("⚠️ Run notebooks 01–16 to generate data.")

    # Model info
    import json
    meta_path = MODELS_V1_DIR / "metadata.json"
    if meta_path.exists():
        with open(meta_path) as fh:
            meta = json.load(fh)
        st.caption(f"Model: **{meta.get('algorithm','?')}** v{meta.get('version','?')}")
        st.caption(f"ROC-AUC: **{meta.get('roc_auc','?')}**")
        st.caption(f"Recall:  **{meta.get('recall','?')}**")


# ─── TAB 1: Executive Overview ────────────────────────────────────────────────
if tab_selection == "📊 Executive Overview":
    st.markdown("# 📊 Executive Overview")
    st.markdown('<span class="section-tag">Live Workforce Intelligence</span>', unsafe_allow_html=True)

    if not data_ready:
        st.warning("⚠️ Run notebooks 01–16 to generate employee intelligence data.")
        st.stop()

    # KPI Cards
    total        = len(intel_df)
    high_risk    = int((intel_df["Risk"] == "High").sum())
    avg_eng      = round(intel_df["Engagement"].mean(), 1)
    medium_risk  = int((intel_df["Risk"] == "Medium").sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Total Employees</div>
            <div class="kpi-value">{total:,}</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        pct = round(high_risk / total * 100, 1)
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">High Attrition Risk</div>
            <div class="kpi-value" style="color:#FF5C5C">{high_risk:,}</div>
            <div class="kpi-label">{pct}% of workforce</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Avg Engagement</div>
            <div class="kpi-value" style="color:#43D9A0">{avg_eng}%</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">Medium Risk</div>
            <div class="kpi-value" style="color:#FFB347">{medium_risk:,}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("### Attrition Risk by Department")
        dept_risk = (
            intel_df.groupby("Dept")["Risk"]
            .value_counts().unstack(fill_value=0)
        )
        for risk in ["High", "Medium", "Low"]:
            if risk not in dept_risk.columns:
                dept_risk[risk] = 0

        fig, ax = plt.subplots(figsize=(8, 4), facecolor="none")
        ax.set_facecolor("none")
        x = range(len(dept_risk))
        w = 0.25
        ax.bar([i - w for i in x], dept_risk.get("High", 0),
               width=w, label="High", color="#FF5C5C", alpha=0.85)
        ax.bar([i     for i in x], dept_risk.get("Medium", 0),
               width=w, label="Medium", color="#FFB347", alpha=0.85)
        ax.bar([i + w for i in x], dept_risk.get("Low", 0),
               width=w, label="Low", color="#43D9A0", alpha=0.85)
        ax.set_xticks(list(x))
        ax.set_xticklabels(dept_risk.index, rotation=15, ha="right", color="#E8EAED", fontsize=9)
        ax.set_ylabel("Employees", color="#9AA0B8")
        ax.tick_params(colors="#9AA0B8")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        for spine in ["bottom","left"]:
            ax.spines[spine].set_color("#9AA0B8")
        ax.legend(facecolor="#1A1B2E", edgecolor="#9AA0B8", labelcolor="#E8EAED")
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()

    with col_right:
        st.markdown("### Engagement by Department")
        dept_eng = intel_df.groupby("Dept")["Engagement"].mean().sort_values()
        fig, ax  = plt.subplots(figsize=(8, 4), facecolor="none")
        ax.set_facecolor("none")
        colors   = ["#FF5C5C" if v < 50 else "#6C63FF" for v in dept_eng.values]
        ax.barh(dept_eng.index, dept_eng.values, color=colors, alpha=0.85, edgecolor="none")
        ax.axvline(dept_eng.mean(), color="#FFB347", linestyle="--", lw=1.5, label="Overall avg")
        ax.set_xlabel("Avg Engagement %", color="#9AA0B8")
        ax.tick_params(colors="#9AA0B8")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        for spine in ["bottom","left"]:
            ax.spines[spine].set_color("#9AA0B8")
        ax.legend(facecolor="#1A1B2E", edgecolor="#9AA0B8", labelcolor="#E8EAED")
        plt.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close()


# ─── TAB 2: Attrition Risk Explorer ──────────────────────────────────────────
elif tab_selection == "⚠️ Attrition Risk":
    st.markdown("# ⚠️ Attrition Risk Explorer")

    if not data_ready:
        st.warning("⚠️ Intelligence data not available yet. Run notebooks 01–16 first.")
        st.stop()

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        dept_filter = st.selectbox("Department", ["All"] + sorted(intel_df["Dept"].unique().tolist()))
    with col2:
        risk_filter = st.selectbox("Risk Level", ["All", "High", "Medium", "Low"])
    with col3:
        max_rows = st.slider("Max rows", 20, len(intel_df), 50)

    filtered = intel_df.copy()
    if dept_filter != "All":
        filtered = filtered[filtered["Dept"] == dept_filter]
    if risk_filter != "All":
        filtered = filtered[filtered["Risk"] == risk_filter]
    filtered = filtered.sort_values("Attrition_Prob", ascending=False).head(max_rows)

    # Style the Risk column
    def risk_color(val):
        colors_map = {"High": "#FF5C5C", "Medium": "#FFB347", "Low": "#43D9A0"}
        return f"color: {colors_map.get(val, '#E8EAED')}"

    display_cols = ["Employee_ID", "Dept", "Role", "Attrition_Prob", "Risk", "Engagement"]
    st.dataframe(
        filtered[display_cols].style.applymap(risk_color, subset=["Risk"])
        .format({"Attrition_Prob": "{:.1%}", "Engagement": "{:.1f}%"}),
        use_container_width=True
    )
    st.caption(f"Showing {len(filtered)} of {len(intel_df)} employees")

    # Live predict form
    st.markdown("---")
    st.markdown("### 🔮 Real-Time Attrition Prediction")
    st.info("Enter an employee profile to get an instant risk prediction from the trained model.")

    model_path = MODELS_V1_DIR / "attrition_pipeline.joblib"
    if not model_path.exists():
        st.warning("Model not yet trained. Run notebooks 06–07 first.")
    else:
        with st.form("predict_form"):
            p1, p2, p3 = st.columns(3)
            with p1:
                age        = st.slider("Age", 18, 60, 32)
                monthly_income = st.number_input("Monthly Income ($)", 1000, 25000, 5000)
                job_sat    = st.slider("Job Satisfaction (1-4)", 1, 4, 3)
            with p2:
                years_co   = st.slider("Years at Company", 0, 30, 5)
                years_promo = st.slider("Years Since Last Promotion", 0, 15, 1)
                env_sat    = st.slider("Environment Satisfaction (1-4)", 1, 4, 3)
            with p3:
                wlb        = st.slider("Work-Life Balance (1-4)", 1, 4, 3)
                overtime   = st.selectbox("OverTime", ["No", "Yes"])
                total_yrs  = st.slider("Total Working Years", 0, 40, 10)

            submitted = st.form_submit_button("🔮 Predict Risk", use_container_width=True)

        if submitted:
            import joblib
            pipeline = joblib.load(model_path)
            from app.utils.config import FEATURES_PATH
            feat_df  = pd.read_csv(FEATURES_PATH)
            feature_cols = [c for c in feat_df.columns if c != "Attrition_Binary"]

            # Build feature row
            row = {col: 0 for col in feature_cols}
            row["Age"]                     = age
            row["MonthlyIncome"]           = monthly_income
            row["JobSatisfaction"]         = job_sat
            row["EnvironmentSatisfaction"] = env_sat
            row["WorkLifeBalance"]         = wlb
            row["YearsAtCompany"]          = years_co
            row["YearsSinceLastPromotion"] = years_promo
            row["TotalWorkingYears"]       = total_yrs
            row["OverTime_Binary"]         = 1 if overtime == "Yes" else 0

            # Engineered features
            row["income_per_year_at_company"] = monthly_income / max(years_co, 1)
            row["promo_gap"]               = years_promo
            row["composite_satisfaction"]  = (job_sat + env_sat + 3 + wlb) / 4
            row["experience_ratio"]        = years_co / max(total_yrs, 1)

            X = pd.DataFrame([row])[feature_cols]
            prob  = float(pipeline.predict_proba(X)[0, 1])
            risk  = "High" if prob >= 0.60 else ("Medium" if prob >= 0.30 else "Low")
            color = "#FF5C5C" if risk == "High" else ("#FFB347" if risk == "Medium" else "#43D9A0")

            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.05);border:1px solid {color};
                        border-radius:16px;padding:24px;text-align:center;margin-top:16px">
                <div style="font-size:0.8rem;color:#9AA0B8;text-transform:uppercase;letter-spacing:0.1em">
                    Attrition Risk Level
                </div>
                <div style="font-size:3rem;font-weight:700;color:{color};margin:8px 0">{risk}</div>
                <div style="font-size:1.2rem;color:#E8EAED">Probability: {prob:.1%}</div>
            </div>
            """, unsafe_allow_html=True)


# ─── TAB 3: Skill Gaps ────────────────────────────────────────────────────────
elif tab_selection == "🎯 Skill Gaps":
    st.markdown("# 🎯 Skill Gap Analysis")

    if len(gaps_df) == 0:
        st.warning("Skill gap data not yet generated. Run notebooks 12–14 first.")
        st.stop()

    # Severity filter
    sev_col1, sev_col2 = st.columns([2, 5])
    with sev_col1:
        sev_filter = st.selectbox("Severity", ["ALL", "HIGH", "MEDIUM", "LOW"])

    display_gaps = gaps_df.copy()
    if sev_filter != "ALL":
        display_gaps = display_gaps[display_gaps["severity"] == sev_filter]

    # Top 15 bar chart
    st.markdown("### Organisation-Wide Skill Gaps")
    top15 = display_gaps.head(15).copy()
    fig, ax = plt.subplots(figsize=(10, 5), facecolor="none")
    ax.set_facecolor("none")
    sev_colors = {"HIGH": "#FF5C5C", "MEDIUM": "#FFB347", "LOW": "#43D9A0"}
    bar_colors = [sev_colors.get(s, "#6C63FF") for s in top15["severity"]]
    ax.barh(top15["gap_skill"][::-1], top15["employees_missing"][::-1],
            color=bar_colors[::-1], alpha=0.85, edgecolor="none")
    ax.set_xlabel("Employees Missing Skill", color="#9AA0B8")
    ax.tick_params(colors="#9AA0B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for spine in ["bottom","left"]:
        ax.spines[spine].set_color("#9AA0B8")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=c, label=s) for s,c in sev_colors.items()],
              facecolor="#1A1B2E", edgecolor="#9AA0B8", labelcolor="#E8EAED",
              loc="lower right")
    plt.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close()

    # Full table
    st.markdown("### Full Gap Table")
    st.dataframe(
        display_gaps[["gap_skill", "employees_missing", "avg_importance",
                       "severity", "roles_affected"]].reset_index(drop=True),
        use_container_width=True
    )

    # Employee drill-down
    if data_ready:
        st.markdown("---")
        st.markdown("### Employee Skill Gap Drill-Down")
        emp_ids = sorted(intel_df["Employee_ID"].unique())
        selected_id = st.selectbox("Select Employee ID", emp_ids)
        row = intel_df[intel_df["Employee_ID"] == selected_id].iloc[0]
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Role", row.get("Role", "—"))
            st.metric("Department", row.get("Dept", "—"))
            st.metric("Attrition Risk", f"{row.get('Attrition_Prob',0)*100:.1f}%")
        with col_b:
            st.metric("Engagement", f"{row.get('Engagement',0):.1f}%")
            skill_gap = row.get("Skill_Gap", "")
            st.markdown("**Top Skill Gaps:**")
            if pd.notna(skill_gap) and skill_gap:
                for g in str(skill_gap).split(" | "):
                    st.markdown(f"- 🎯 {g.strip()}")
            else:
                st.success("✅ No skill gaps identified")


# ─── TAB 4: Learning Recommendations ─────────────────────────────────────────
elif tab_selection == "📚 Learning Plans":
    st.markdown("# 📚 Learning Plans")

    if len(recs_df) == 0:
        st.warning("Recommendation data not yet generated. Run notebooks 12–15 first.")
        st.stop()

    # Search by employee id
    col1, col2 = st.columns([1, 4])
    with col1:
        search_id = st.number_input("Employee ID", min_value=1, max_value=9999, value=1)
    with col2:
        st.markdown("")  # spacer

    match = recs_df[recs_df["employee_id"] == search_id]
    if len(match):
        row = match.iloc[0]
        st.markdown(f"""
        <div style="background:rgba(108,99,255,0.1);border:1px solid rgba(108,99,255,0.3);
                    border-radius:16px;padding:24px;margin-bottom:24px">
            <div style="color:#9AA0B8;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.1em">
                Learning Plan — Employee #{search_id}
            </div>
            <div style="color:#E8EAED;font-size:1.1rem;margin:8px 0">
                <strong>Top Skill Gap:</strong> {row.get('top_gap_skill','—')}
            </div>
            <div style="color:#6C63FF;font-size:1.2rem;font-weight:600">
                📚 {row.get('primary_recommendation','—')}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"Employee {search_id} not found in recommendations. They may have no skill gaps.")

    st.markdown("### All Employee Learning Plans")
    st.dataframe(
        recs_df.rename(columns={
            "employee_id":          "Employee ID",
            "top_gap_skill":        "Top Skill Gap",
            "importance":           "Importance",
            "primary_recommendation":"Recommended Course",
        }).reset_index(drop=True),
        use_container_width=True
    )
    st.caption(f"{len(recs_df):,} employees have learning plans")
