"""Page 11 – Role Comparison"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.markdown("## ⚖️ Job Role Comparison")
st.caption("Compare two or three career roles across skills, salaries, experience requirements and opportunities.")

df = st.session_state.get("df", pd.DataFrame())
if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.analytics import compare_roles, get_filter_options

opts = get_filter_options(df)
all_roles = sorted(opts["job_roles"])

st.markdown("### 🎭 Select Roles to Compare")
c1, c2, c3 = st.columns(3)
with c1:
    role1 = st.selectbox("Role 1", all_roles, key="rc_r1", index=0)
with c2:
    role2 = st.selectbox("Role 2", all_roles, key="rc_r2", index=min(1, len(all_roles)-1))
with c3:
    role3_options = ["None"] + all_roles
    role3 = st.selectbox("Role 3 (optional)", role3_options, key="rc_r3", index=0)

roles_to_compare = [role1, role2]
if role3 and role3 != "None":
    roles_to_compare.append(role3)

if st.button("⚖️ Compare Roles", type="primary", use_container_width=True):
    with st.spinner("Comparing roles..."):
        comparison = compare_roles(df, roles_to_compare)
    st.session_state["last_comparison"] = comparison

comparison = st.session_state.get("last_comparison")

if not comparison:
    st.info("👆 Select roles and click **Compare Roles** to begin.")
    st.stop()

roles = list(comparison.keys())
st.markdown("---")

# ── Posting Counts ────────────────────────────────────────
st.markdown("### 📊 Job Posting Counts")
count_data = {r: comparison[r]["posting_count"] for r in roles}
fig_count = px.bar(
    x=list(count_data.keys()), y=list(count_data.values()),
    color=list(count_data.keys()),
    color_discrete_sequence=["#3b82d4", "#0ea5c9", "#7c5cd8"],
    labels={"x": "Role", "y": "Job Postings"},
    text_auto=True
)
fig_count.update_layout(
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    font_color="#f0f4f8", height=320, margin=dict(l=0, r=0, t=20, b=0), showlegend=False
)
st.plotly_chart(fig_count, use_container_width=True)

# ── Salary Comparison ─────────────────────────────────────
st.markdown("### 💰 Salary Comparison")
sal_data = []
for r in roles:
    avg = comparison[r].get("avg_salary")
    med = comparison[r].get("median_salary")
    if avg:
        sal_data.append({"role": r, "avg": avg, "median": med or avg})

if sal_data:
    sal_df = pd.DataFrame(sal_data)
    fig_sal = go.Figure()
    fig_sal.add_trace(go.Bar(
        name="Average", x=sal_df["role"], y=sal_df["avg"],
        marker_color="#3b82d4", text=sal_df["avg"].apply(lambda x: f"₹{x:,.0f}")
    ))
    fig_sal.add_trace(go.Bar(
        name="Median", x=sal_df["role"], y=sal_df["median"],
        marker_color="#0ea5c9", text=sal_df["median"].apply(lambda x: f"₹{x:,.0f}")
    ))
    fig_sal.update_layout(
        barmode="group",
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=380, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig_sal, use_container_width=True)
else:
    st.info("No salary data available for the selected roles.")

# ── Skills Comparison ─────────────────────────────────────
st.markdown("### 🔥 Top Skills Comparison")
skill_cols = st.columns(len(roles))
for i, role in enumerate(roles):
    with skill_cols[i]:
        st.markdown(f"**{role}**")
        top_skills = comparison[role]["top_skills"]
        all_other_skills = set()
        for other in roles:
            if other != role:
                all_other_skills.update(comparison[other]["top_skills"])
        for s in top_skills:
            if s in all_other_skills:
                st.markdown(f"<span class='skill-tag' style='background:rgba(34,197,94,0.15);color:#22c55e;border-color:rgba(34,197,94,0.3);'>✓ {s}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='skill-tag'>{s}</span>", unsafe_allow_html=True)
        st.caption(f"{len(top_skills)} top skills shown. ✓ = shared with other roles")

# ── Skill Overlap Analysis ────────────────────────────────
st.markdown("### 🔗 Shared Skills Across Roles")
skill_sets = {r: set(comparison[r]["top_skills"]) for r in roles}
all_skills_union = set().union(*skill_sets.values())
shared_all = set.intersection(*skill_sets.values())
shared_data = []
for skill in all_skills_union:
    present_in = [r for r in roles if skill in skill_sets[r]]
    shared_data.append({"skill": skill, "in_roles": len(present_in), "roles": ", ".join(present_in)})
shared_df = pd.DataFrame(shared_data).sort_values("in_roles", ascending=False)

if shared_all:
    st.success(f"Skills common to ALL selected roles: {', '.join(sorted(shared_all))}")

with st.expander("📋 Full Skill Overlap Table"):
    st.dataframe(shared_df, use_container_width=True, hide_index=True)

# ── Experience Distribution ───────────────────────────────
st.markdown("### 📈 Experience Level Distribution")
exp_data = []
for role in roles:
    for level, count in comparison[role]["experience_dist"].items():
        exp_data.append({"role": role, "experience": level, "count": count})

if exp_data:
    exp_df = pd.DataFrame(exp_data)
    fig_exp = px.bar(
        exp_df, x="experience", y="count", color="role",
        barmode="group",
        color_discrete_sequence=["#3b82d4", "#0ea5c9", "#7c5cd8"],
        labels={"experience": "Experience Level", "count": "Job Count"}
    )
    fig_exp.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#f0f4f8", height=360, margin=dict(l=0, r=0, t=20, b=0)
    )
    st.plotly_chart(fig_exp, use_container_width=True)

# ── Summary Table ─────────────────────────────────────────
st.markdown("### 📋 Comparison Summary Table")
summary = []
for role in roles:
    r = comparison[role]
    summary.append({
        "Role": role,
        "Job Postings": r["posting_count"],
        "Avg Salary (₹)": f"₹{r['avg_salary']:,.0f}" if r.get("avg_salary") else "N/A",
        "Median Salary (₹)": f"₹{r['median_salary']:,.0f}" if r.get("median_salary") else "N/A",
        "Top Skills": ", ".join(r["top_skills"][:5]),
    })
st.dataframe(pd.DataFrame(summary), use_container_width=True, hide_index=True)
