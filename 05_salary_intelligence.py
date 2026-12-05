"""Page 05 – Salary Intelligence"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.markdown("## 💰 Salary Intelligence")
st.caption("Comprehensive salary analysis across roles, locations, industries and experience levels.")

df_full = st.session_state.get("df", pd.DataFrame())
if df_full.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.analytics import (
    get_filter_options, apply_filters, salary_by_role,
    salary_by_location, salary_by_experience, salary_distribution
)

opts = get_filter_options(df_full)

with st.expander("🔧 Filters", expanded=False):
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        sel_ind = st.multiselect("Industry", opts["industries"], key="si_ind")
    with fc2:
        sel_exp = st.multiselect("Experience", opts["experience_levels"], key="si_exp")
    with fc3:
        sel_wm = st.multiselect("Work Mode", opts["work_modes"], key="si_wm")

filters = {}
if sel_ind: filters["industry"] = sel_ind
if sel_exp: filters["experience"] = sel_exp
if sel_wm: filters["work_mode"] = sel_wm
df = apply_filters(df_full, filters)

sal = df["salary_avg"].dropna()
sal = sal[sal > 0]

if sal.empty:
    st.warning("No salary data available for the selected filters.")
    st.stop()

# ── Summary Metrics ───────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
with c1: st.metric("📊 Jobs with Salary", f"{len(sal):,}")
with c2: st.metric("💰 Avg Salary", f"₹{sal.mean():,.0f}")
with c3: st.metric("📉 Median Salary", f"₹{sal.median():,.0f}")
with c4: st.metric("⬇️ Min Salary", f"₹{sal.min():,.0f}")
with c5: st.metric("⬆️ Max Salary", f"₹{sal.max():,.0f}")

st.markdown("---")

# ── Distribution ──────────────────────────────────────────
st.markdown("#### 📊 Salary Distribution")
fig = px.histogram(
    sal, nbins=50,
    color_discrete_sequence=["#3b82d4"],
    labels={"value": "Annual Salary (₹)"},
    marginal="box"
)
fig.update_layout(
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0)
)
st.plotly_chart(fig, use_container_width=True)

# ── By Role ───────────────────────────────────────────────
st.markdown("#### 💼 Salary by Job Role")
role_sal = salary_by_role(df)
if not role_sal.empty:
    top_n = st.slider("Top N roles", 5, 25, 15, key="si_top_roles")
    fig2 = go.Figure()
    top_role_sal = role_sal.head(top_n)
    fig2.add_trace(go.Bar(
        name="Average", x=top_role_sal["job_title"], y=top_role_sal["avg"],
        marker_color="#3b82d4"
    ))
    fig2.add_trace(go.Bar(
        name="Median", x=top_role_sal["job_title"], y=top_role_sal["median"],
        marker_color="#0ea5c9"
    ))
    fig2.update_layout(
        barmode="group",
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=400, xaxis_tickangle=-30,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("📋 Salary by Role Table"):
        st.dataframe(
            role_sal,
            use_container_width=True, hide_index=True,
            column_config={
                "avg": st.column_config.NumberColumn("Avg (₹)", format="₹%.0f"),
                "median": st.column_config.NumberColumn("Median (₹)", format="₹%.0f"),
                "min": st.column_config.NumberColumn("Min (₹)", format="₹%.0f"),
                "max": st.column_config.NumberColumn("Max (₹)", format="₹%.0f"),
            }
        )

# ── By Location ───────────────────────────────────────────
st.markdown("#### 📍 Salary by Location")
loc_sal = salary_by_location(df)
if not loc_sal.empty:
    loc_col = loc_sal.columns[0]
    fig3 = px.bar(
        loc_sal.head(15), x=loc_col, y="avg",
        error_y=None,
        color="avg", color_continuous_scale="Blues",
        labels={"avg": "Avg Salary (₹)"},
        hover_data={"median": True, "postings": True}
    )
    fig3.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=380, xaxis_tickangle=-30,
        margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig3, use_container_width=True)

# ── By Experience ─────────────────────────────────────────
st.markdown("#### 📈 Salary by Experience Level")
exp_sal = salary_by_experience(df)
if not exp_sal.empty:
    fig4 = px.bar(
        exp_sal, x="experience_level", y="avg",
        color="experience_level",
        color_discrete_sequence=["#3b82d4", "#0ea5c9", "#22c55e", "#f59e0b"],
        labels={"avg": "Avg Salary (₹)", "experience_level": "Experience"},
        hover_data={"median": True}
    )
    fig4.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=360, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Box Plot by Role ─────────────────────────────────────
st.markdown("#### 📦 Salary Box Plot by Role")
top_roles = df["job_title"].value_counts().head(10).index.tolist()
box_df = df[df["job_title"].isin(top_roles) & df["salary_avg"].notna() & (df["salary_avg"] > 0)]
if not box_df.empty:
    fig5 = px.box(
        box_df, x="job_title", y="salary_avg",
        color="job_title",
        labels={"salary_avg": "Salary (₹)", "job_title": "Role"},
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig5.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=400, xaxis_tickangle=-30,
        margin=dict(l=0, r=0, t=20, b=0), showlegend=False
    )
    st.plotly_chart(fig5, use_container_width=True)

# ── Disclaimer ────────────────────────────────────────────
st.caption("ℹ️ Salary figures are from the uploaded dataset. Actual market salaries may vary. Only postings with explicit salary data are included.")

# ── Download ──────────────────────────────────────────────
st.markdown("---")
csv_data = role_sal.to_csv(index=False).encode("utf-8") if not role_sal.empty else b""
st.download_button("📥 Download Salary by Role (CSV)", csv_data, "salary_by_role.csv", "text/csv")
