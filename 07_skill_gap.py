"""Page 07 – Skill Gap Analyzer"""
import streamlit as st
import pandas as pd
import plotly.express as px

st.markdown("## 🎯 Skill Gap Analyzer")
st.caption("Compare your skills against actual job market requirements to identify and prioritize skill gaps.")

df = st.session_state.get("df", pd.DataFrame())
if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.skill_gap import analyze_skill_gap
from src.analytics import get_filter_options
from src.skill_extraction import ALL_SKILLS

opts = get_filter_options(df)

# ── User Input ────────────────────────────────────────────
st.markdown("### 👤 Your Profile")
col1, col2 = st.columns(2)

with col1:
    target_role = st.selectbox("🎯 Target Job Role", opts["job_roles"], key="sg_role")
    experience = st.selectbox("📈 Experience Level",
                               ["All"] + opts["experience_levels"], key="sg_exp")

with col2:
    industry = st.selectbox("🏭 Preferred Industry", ["All"] + opts["industries"], key="sg_ind")
    location = st.selectbox("📍 Preferred Location", ["All"] + opts["locations"], key="sg_loc")

st.markdown("**🛠️ Your Current Skills**")
st.caption("Select all skills you currently have:")

# Skill categories for organized selection
tech_col, soft_col = st.columns(2)
from src.skill_extraction import TECHNICAL_SKILLS, SOFT_SKILLS

with tech_col:
    sel_tech = st.multiselect("Technical Skills", sorted(TECHNICAL_SKILLS), key="sg_tech_skills")
with soft_col:
    sel_soft = st.multiselect("Soft Skills", sorted(SOFT_SKILLS), key="sg_soft_skills")

# Also allow manual entry
extra_skills = st.text_input("➕ Additional skills (comma-separated)", key="sg_extra")
extra_list = [s.strip() for s in extra_skills.split(",") if s.strip()] if extra_skills else []

user_skills = list(set(sel_tech + sel_soft + extra_list))

if st.button("🔍 Analyze Skill Gap", type="primary", use_container_width=True):
    if not user_skills:
        st.warning("Please select at least one skill to analyze your gap.")
    else:
        with st.spinner("Analyzing skill gap against job market data..."):
            result = analyze_skill_gap(
                user_skills, target_role, df,
                experience_level=experience if experience != "All" else None,
                industry=industry if industry != "All" else None,
                location=location if location != "All" else None
            )

        if not result.get("success"):
            st.error(result.get("message", "Analysis failed."))
        else:
            st.markdown("---")
            st.markdown(f"### 📊 Skill Gap Analysis for **{target_role}**")
            st.caption(f"Based on {result['total_postings']} job postings in the dataset.")

            # Coverage Score
            cov = result["coverage_score"]
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("📊 Skill Coverage", f"{cov}%")
            with c2:
                st.metric("✅ Skills You Have", len(result["matched_skills"]))
            with c3:
                st.metric("❌ Skills to Develop", len(result["missing_skills"]))

            bar_color = "#22c55e" if cov >= 70 else "#f59e0b" if cov >= 40 else "#ef4444"
            st.markdown(f"""
            <div style='margin:10px 0;'>
                <div style='height:14px;border-radius:7px;background:rgba(255,255,255,0.1);overflow:hidden;'>
                    <div style='height:100%;width:{cov}%;border-radius:7px;background:{bar_color};'></div>
                </div>
                <div style='text-align:right;font-size:0.8rem;color:{bar_color};'>{cov}% coverage</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")

            mc, miss_c = st.columns(2)
            with mc:
                st.markdown("#### ✅ Your Existing Skills")
                for item in result["matched_skills"]:
                    st.markdown(
                        f"<span class='skill-tag skill-tag-matched'>✓ {item['skill']} ({item['demand_pct']}%)</span>",
                        unsafe_allow_html=True
                    )

            with miss_c:
                st.markdown("#### ❌ Missing Skills")
                for item in result["missing_skills"][:20]:
                    p = item["priority"]
                    color = "#ef4444" if p == "high" else "#f59e0b" if p == "medium" else "#94a3b8"
                    icon = "🔴" if p == "high" else "🟡" if p == "medium" else "⚪"
                    st.markdown(
                        f"<span class='skill-tag' style='background:rgba(239,68,68,0.08);color:{color};border-color:{color}33;'>"
                        f"{icon} {item['skill']} – {item['demand_pct']}% demand</span>",
                        unsafe_allow_html=True
                    )

            # Priority visualization
            st.markdown("---")
            st.markdown("#### 🏆 High-Priority Skills to Learn")
            high_p = result.get("high_priority_missing", [])
            if high_p:
                hp_df = pd.DataFrame(high_p)
                fig = px.bar(
                    hp_df, x="demand_pct", y="skill", orientation="h",
                    color="demand_pct", color_continuous_scale="Reds",
                    labels={"demand_pct": "% Jobs Requiring This Skill", "skill": "Skill"}
                )
                fig.update_layout(
                    yaxis={"categoryorder": "total ascending"},
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#f0f4f8", height=300, margin=dict(l=0, r=0, t=20, b=0)
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.success("🎉 You have all high-demand skills for this role!")

            # Recommended next
            st.markdown("#### 🎯 Recommended Next Skills to Learn")
            for item in result.get("recommended_next", []):
                p = item["priority"]
                priority_label = "🔴 High Priority" if p == "high" else "🟡 Medium Priority" if p == "medium" else "Low Priority"
                st.markdown(f"- **{item['skill']}** – required by {item['demand_pct']}% of {target_role} postings | {priority_label}")

            # Relevant postings
            with st.expander("📋 Relevant Job Postings"):
                for job in result.get("relevant_jobs", []):
                    st.markdown(f"- **{job['job_title']}** at {job['company']} | {job['location']} | {job['experience']}")
                    skills_str = job["skills"]
                    st.caption(f"  Skills: {skills_str[:100]}...")

            # Navigate to roadmap
            st.markdown("---")
            if st.button("🗺️ Generate Learning Roadmap for this Role", type="primary"):
                st.session_state["roadmap_role"] = target_role
                st.session_state["roadmap_skills"] = user_skills
                st.session_state["roadmap_missing"] = [s["skill"] for s in result["missing_skills"]]
                st.session_state["current_page"] = "🗺️ AI Career Roadmap"
                st.rerun()

            # Store for session use
            st.session_state["gap_result"] = result
