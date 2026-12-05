"""Page 03 – Skill Demand Analytics"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.markdown("## 🔥 Skill Demand Analytics")
st.caption("NLP-based skill extraction and demand analysis from job descriptions and requirements fields.")

df = st.session_state.get("df", pd.DataFrame())
if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.skill_extraction import (
    compute_skill_demand, compute_monthly_skill_trends,
    identify_emerging_skills, compute_skill_cooccurrence
)
from src.analytics import apply_filters, get_filter_options

# ── Filters ───────────────────────────────────────────────
opts = get_filter_options(df)
with st.expander("🔧 Filters", expanded=False):
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        sel_ind = st.multiselect("Industry", opts["industries"], key="sd_ind")
    with fc2:
        sel_role = st.multiselect("Job Role", opts["job_roles"], key="sd_role")
    with fc3:
        sel_exp = st.multiselect("Experience", opts["experience_levels"], key="sd_exp")

filters = {}
if sel_ind: filters["industry"] = sel_ind
if sel_role: filters["job_role"] = sel_role
if sel_exp: filters["experience"] = sel_exp
df_filtered = apply_filters(df, filters)

st.info(f"📊 Analyzing {len(df_filtered):,} job postings | Evidence-based: each skill counted once per job")

# ── Demand Table ─────────────────────────────────────────
with st.spinner("Computing skill demand..."):
    demand_df = compute_skill_demand(df_filtered)

if demand_df.empty:
    st.warning("No skill data extracted from the filtered dataset.")
    st.stop()

# ── Summary Metrics ───────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total Skills", len(demand_df))
with c2:
    st.metric("Tech Skills", len(demand_df[demand_df["category"]=="technical"]))
with c3:
    st.metric("Soft Skills", len(demand_df[demand_df["category"]=="soft"]))
with c4:
    top = demand_df.iloc[0]
    st.metric("Most Demanded", f"{top['skill']} ({top['pct_jobs']}%)")

st.markdown("---")

# ── Top Skills Bar Chart ──────────────────────────────────
col1, col2 = st.columns([2, 1])
with col1:
    st.markdown("#### 🏆 Top 20 In-Demand Skills")
    n_skills = st.slider("Number of skills to display", 10, 40, 20, key="sd_n")
    top_df = demand_df.head(n_skills)
    fig = px.bar(
        top_df, x="count", y="skill", orientation="h",
        color="category",
        color_discrete_map={"technical": "#3b82d4", "soft": "#0ea5c9"},
        labels={"count": "Job Count", "skill": "Skill"},
        hover_data={"pct_jobs": True, "category": True}
    )
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=550, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("#### 📋 Skill Demand Table")
    view_cat = st.radio("Category", ["All", "Technical", "Soft"], key="sd_cat", horizontal=True)
    show_df = demand_df.copy()
    if view_cat == "Technical":
        show_df = show_df[show_df["category"] == "technical"]
    elif view_cat == "Soft":
        show_df = show_df[show_df["category"] == "soft"]
    st.dataframe(
        show_df[["skill", "count", "pct_jobs", "category"]].head(30),
        use_container_width=True, hide_index=True,
        column_config={
            "pct_jobs": st.column_config.ProgressColumn("% Jobs", min_value=0, max_value=100)
        }
    )

# ── Monthly Skill Trends ──────────────────────────────────
st.markdown("#### 📅 Monthly Skill Demand Trends")
top_n_trends = st.slider("Top N skills for trend chart", 3, 15, 8, key="sd_trend")
with st.spinner("Computing trends..."):
    trend_pivot = compute_monthly_skill_trends(df_filtered, top_n=top_n_trends)

if trend_pivot.empty or len(trend_pivot) < 2:
    st.info("Not enough time-series data to show skill trends. Need at least 2 months of data.")
else:
    trend_long = trend_pivot.reset_index().melt(id_vars="month", var_name="skill", value_name="count")
    fig2 = px.line(
        trend_long, x="month", y="count", color="skill",
        markers=True, color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig2.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0),
        xaxis_tickangle=-45
    )
    st.plotly_chart(fig2, use_container_width=True)

# ── Emerging Skills ───────────────────────────────────────
st.markdown("#### 🚀 Emerging & Declining Skills")
with st.spinner("Identifying trends..."):
    emerging = identify_emerging_skills(df_filtered, min_months=3)

if emerging.empty:
    st.info("Not enough historical data to identify emerging skills (need 3+ months).")
else:
    em_col, dec_col = st.columns(2)
    with em_col:
        st.markdown("**📈 Emerging (Growing)**")
        em = emerging[emerging["growth_rate"] > 0].head(10)
        if not em.empty:
            fig3 = px.bar(em, x="growth_rate", y="skill", orientation="h",
                          color_discrete_sequence=["#22c55e"])
            fig3.update_layout(
                yaxis={"categoryorder": "total ascending"},
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0)
            )
            st.plotly_chart(fig3, use_container_width=True)

    with dec_col:
        st.markdown("**📉 Declining**")
        dec = emerging[emerging["growth_rate"] < 0].tail(10)
        if not dec.empty:
            fig4 = px.bar(dec, x="growth_rate", y="skill", orientation="h",
                          color_discrete_sequence=["#ef4444"])
            fig4.update_layout(
                yaxis={"categoryorder": "total ascending"},
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0)
            )
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info("No declining skills detected.")

# ── Skill Co-occurrence ───────────────────────────────────
with st.expander("🔗 Skill Co-occurrence Matrix (Top 15 Skills)"):
    with st.spinner("Computing co-occurrence..."):
        cooc = compute_skill_cooccurrence(df_filtered, top_n=15)
    if not cooc.empty:
        fig5 = px.imshow(
            cooc, color_continuous_scale="Blues",
            labels={"color": "Co-occurrences"},
            aspect="auto"
        )
        fig5.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f0f4f8", height=450
        )
        st.plotly_chart(fig5, use_container_width=True)
        st.caption("Shows how often pairs of skills appear together in the same job posting.")

# ── Download ──────────────────────────────────────────────
st.markdown("---")
csv = demand_df.to_csv(index=False).encode("utf-8")
st.download_button("📥 Download Skill Demand CSV", csv, "skill_demand.csv", "text/csv")
