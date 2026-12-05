"""Page 02 – Market Overview Dashboard"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.markdown("## 📊 Market Overview Dashboard")

df_full = st.session_state.get("df", pd.DataFrame())

if df_full.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

# ── Global Filters ────────────────────────────────────────
from src.analytics import get_filter_options, apply_filters, compute_kpis

opts = get_filter_options(df_full)

with st.expander("🔧 Global Filters", expanded=False):
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        sel_location = st.multiselect("Location", opts["locations"], key="ov_loc")
    with fc2:
        sel_industry = st.multiselect("Industry", opts["industries"], key="ov_ind")
    with fc3:
        sel_role = st.multiselect("Job Role", opts["job_roles"], key="ov_role")
    with fc4:
        sel_exp = st.multiselect("Experience", opts["experience_levels"], key="ov_exp")

    fc5, fc6, fc7 = st.columns(3)
    with fc5:
        sel_emp = st.multiselect("Employment Type", opts["employment_types"], key="ov_emp")
    with fc6:
        sel_wm = st.multiselect("Work Mode", opts["work_modes"], key="ov_wm")
    with fc7:
        sel_search = st.text_input("Search", key="ov_search")

filters = {}
if sel_location: filters["location"] = sel_location
if sel_industry: filters["industry"] = sel_industry
if sel_role: filters["job_role"] = sel_role
if sel_exp: filters["experience"] = sel_exp
if sel_emp: filters["employment_type"] = sel_emp
if sel_wm: filters["work_mode"] = sel_wm
if sel_search: filters["search"] = sel_search

df = apply_filters(df_full, filters)

if df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ── KPI Cards ──────────────────────────────────────────────
st.markdown("### 📌 Key Performance Indicators")
kpis = compute_kpis(df)

k1, k2, k3, k4, k5, k6, k7, k8 = st.columns(8)
metrics = [
    (k1, "📋", "Total Jobs", f"{kpis['total_jobs']:,}"),
    (k2, "🏢", "Companies", f"{kpis['total_companies']:,}"),
    (k3, "🎭", "Roles", f"{kpis['unique_roles']:,}"),
    (k4, "⚡", "Skills", f"{kpis['unique_skills']:,}"),
    (k5, "🔥", "Top Skill", kpis.get("top_skill", "N/A")),
    (k6, "📍", "Top Location", kpis.get("top_location", "N/A")),
    (k7, "💰", "Avg Salary", f"₹{kpis['avg_salary']:,.0f}" if kpis.get("avg_salary") else "N/A"),
    (k8, "📅", "Last Updated", kpis.get("last_updated", "N/A")),
]
for col, icon, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-icon'>{icon}</div>
            <div class='kpi-value' style='font-size:1.1rem;'>{value}</div>
            <div class='kpi-label'>{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ── Charts Row 1 ──────────────────────────────────────────
from src.analytics import (
    top_skills_chart_data, monthly_job_trends, industry_distribution,
    location_distribution, salary_distribution, experience_distribution,
    work_mode_distribution, company_posting_counts, role_skill_heatmap_data
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 🔥 Top 15 In-Demand Skills")
    skills_df = top_skills_chart_data(df, n=15)
    if not skills_df.empty:
        fig = px.bar(
            skills_df, x="count", y="skill", orientation="h",
            color="pct", color_continuous_scale="Blues",
            labels={"count": "Job Count", "skill": "Skill", "pct": "% of Jobs"},
            hover_data={"pct": True}
        )
        fig.update_layout(
            yaxis={"categoryorder": "total ascending"},
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=450, margin=dict(l=0, r=0, t=20, b=0)
        )
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### 📅 Monthly Job Posting Trends")
    trend_df = monthly_job_trends(df)
    if not trend_df.empty:
        fig2 = px.line(
            trend_df, x="month", y="count",
            markers=True, color_discrete_sequence=["#3b82d4"]
        )
        fig2.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=450, margin=dict(l=0, r=0, t=20, b=0),
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ──────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.markdown("#### 🏭 Industry Distribution")
    ind_df = industry_distribution(df)
    if not ind_df.empty:
        fig3 = px.pie(
            ind_df.head(10), names="industry", values="count",
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        fig3.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0)
        )
        st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.markdown("#### 📍 Location-wise Opportunities")
    loc_df = location_distribution(df)
    if not loc_df.empty:
        loc_col = loc_df.columns[0]
        fig4 = px.bar(
            loc_df.head(12), x=loc_col, y="count",
            color="count", color_continuous_scale="Teal",
            labels={"count": "Job Postings"}
        )
        fig4.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0),
            xaxis_tickangle=-30
        )
        st.plotly_chart(fig4, use_container_width=True)

# ── Charts Row 3 ──────────────────────────────────────────
col5, col6, col7 = st.columns(3)

with col5:
    st.markdown("#### 📊 Experience Level")
    exp_df = experience_distribution(df)
    if not exp_df.empty:
        fig5 = px.pie(
            exp_df, names="experience_level", values="count",
            hole=0.4, color_discrete_sequence=["#3b82d4", "#0ea5c9", "#22c55e", "#f59e0b"]
        )
        fig5.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0)
        )
        st.plotly_chart(fig5, use_container_width=True)

with col6:
    st.markdown("#### 🌐 Work Mode")
    wm_df = work_mode_distribution(df)
    if not wm_df.empty:
        fig6 = px.pie(
            wm_df, names="work_mode", values="count",
            hole=0.4, color_discrete_sequence=["#3b82d4", "#0ea5c9", "#7c5cd8"]
        )
        fig6.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0)
        )
        st.plotly_chart(fig6, use_container_width=True)

with col7:
    st.markdown("#### 🏢 Top Companies")
    comp_df = company_posting_counts(df, n=10)
    if not comp_df.empty:
        fig7 = px.bar(
            comp_df, x="count", y="company_name", orientation="h",
            color_discrete_sequence=["#3b82d4"]
        )
        fig7.update_layout(
            yaxis={"categoryorder": "total ascending"},
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0)
        )
        st.plotly_chart(fig7, use_container_width=True)

# ── Salary Distribution ────────────────────────────────────
st.markdown("#### 💰 Salary Distribution")
sal = salary_distribution(df)
if not sal.empty:
    fig8 = px.histogram(
        sal, nbins=40, color_discrete_sequence=["#3b82d4"],
        labels={"value": "Salary (INR)", "count": "Job Count"}
    )
    fig8.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=300, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig8, use_container_width=True)
else:
    st.info("Salary data not available for the selected filters.")

# ── Role × Skill Heatmap ───────────────────────────────────
st.markdown("#### 🔥 Role × Skill Heatmap")
heatmap_df = role_skill_heatmap_data(df, top_roles=8, top_skills=10)
if not heatmap_df.empty:
    fig9 = px.imshow(
        heatmap_df, color_continuous_scale="Blues",
        labels={"x": "Role", "y": "Skill", "color": "Job Count"},
        aspect="auto"
    )
    fig9.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=400, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig9, use_container_width=True)

# ── Filter Summary ────────────────────────────────────────
if filters:
    st.caption(f"Showing {len(df):,} of {len(df_full):,} jobs with active filters: {list(filters.keys())}")
else:
    st.caption(f"Showing all {len(df):,} job postings. Use filters above to narrow down.")
