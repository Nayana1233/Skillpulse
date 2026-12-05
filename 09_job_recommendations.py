"""Page 09 – Job Recommendations"""
import streamlit as st
import pandas as pd

st.markdown("## 💼 Job Recommendations")
st.caption("Personalized job recommendations powered by TF-IDF and skill matching.")

df = st.session_state.get("df", pd.DataFrame())
if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.recommendation import recommend_jobs
from src.analytics import get_filter_options
from src.skill_extraction import TECHNICAL_SKILLS, SOFT_SKILLS

opts = get_filter_options(df)

st.markdown("### 👤 Your Job Preferences")

col1, col2 = st.columns(2)
with col1:
    target_role = st.selectbox("🎯 Target Role (optional)", ["All"] + opts["job_roles"], key="jr_role")
    experience = st.selectbox("📈 Experience Level", ["All"] + opts["experience_levels"], key="jr_exp")
with col2:
    location = st.selectbox("📍 Preferred Location", ["All"] + opts["locations"], key="jr_loc")
    work_mode = st.selectbox("🌐 Work Mode", ["All"] + opts["work_modes"], key="jr_wm")

industry = st.selectbox("🏭 Preferred Industry", ["All"] + opts["industries"], key="jr_ind")

st.markdown("**🛠️ Your Skills**")
tech_skills = st.multiselect("Technical Skills", sorted(TECHNICAL_SKILLS), key="jr_tech")
soft_skills = st.multiselect("Soft Skills", sorted(SOFT_SKILLS), key="jr_soft")
extra = st.text_input("Additional Skills (comma-separated)", key="jr_extra")
extra_list = [s.strip() for s in extra.split(",") if s.strip()]
user_skills = list(set(tech_skills + soft_skills + extra_list))

top_n = st.slider("Number of recommendations", 5, 20, 10, key="jr_topn")

rec_btn = st.button("🔍 Get Job Recommendations", type="primary", use_container_width=True)

if rec_btn:
    if not user_skills:
        st.warning("Please select at least one skill to get recommendations.")
    else:
        with st.spinner("Finding the best matching jobs..."):
            recs = recommend_jobs(
                user_skills=user_skills,
                df=df,
                target_role=target_role if target_role != "All" else None,
                experience=experience if experience != "All" else None,
                location=location if location != "All" else None,
                industry=industry if industry != "All" else None,
                work_mode=work_mode if work_mode != "All" else None,
                top_n=top_n
            )
        st.session_state["last_recommendations"] = recs
        st.session_state["rec_skills"] = user_skills

recs = st.session_state.get("last_recommendations", pd.DataFrame())

if recs is not None and not recs.empty:
    user_skills_display = st.session_state.get("rec_skills", [])
    st.markdown("---")
    st.markdown(f"### 📋 Top {len(recs)} Job Recommendations")
    st.caption(
        "⚠️ Recommendation scores are based on TF-IDF similarity and skill overlap. "
        "They indicate relevance, not hiring probability."
    )

    for i, (_, row) in enumerate(recs.iterrows()):
        score = row.get("recommendation_score", 0)
        skill_pct = row.get("skill_match_pct", 0)

        with st.container():
            st.markdown(f"""
            <div style='background:rgba(30,58,95,0.4);border:1px solid rgba(59,130,212,0.2);
                 border-radius:12px;padding:1rem;margin-bottom:0.8rem;'>
                <div style='display:flex;justify-content:space-between;align-items:start;'>
                    <div>
                        <strong style='font-size:1.05rem;color:#f0f4f8;'>
                            {i+1}. {row.get('job_title','')}
                        </strong>
                        <span style='margin-left:12px;background:rgba(59,130,212,0.2);
                             color:#3b82d4;padding:2px 8px;border-radius:10px;font-size:0.8rem;'>
                            Score: {score:.1f}
                        </span>
                    </div>
                    <div style='text-align:right;'>
                        <span style='color:#22c55e;font-size:0.85rem;'>
                            Skill Match: {skill_pct:.0f}%
                        </span>
                    </div>
                </div>
                <div style='color:#94a3b8;font-size:0.85rem;margin-top:4px;'>
                    🏢 {row.get('company_name','')} | 
                    📍 {row.get('location','')} | 
                    🌐 {row.get('work_mode','')} | 
                    📈 {row.get('experience_level','')}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with st.expander(f"📋 Details – {row.get('job_title', '')}"):
            d1, d2 = st.columns(2)
            with d1:
                sal = row.get("salary_avg")
                st.markdown(f"**Salary:** {'₹' + f'{sal:,.0f}' if pd.notna(sal) and sal > 0 else 'Not disclosed'}")
                st.markdown(f"**Industry:** {row.get('industry', 'N/A')}")
                st.markdown(f"**Employment Type:** {row.get('employment_type', 'N/A')}")
            with d2:
                st.markdown(f"**Why Recommended:** {row.get('reason', 'Based on skill similarity')}")
                url = row.get("application_url")
                if url and str(url).startswith("http"):
                    st.markdown(f"[🔗 Apply Now]({url})")

            st.markdown("**Matched Skills:**")
            matched = row.get("matched_skills", "")
            if matched:
                for s in matched.split(", "):
                    if s:
                        st.markdown(f"<span class='skill-tag skill-tag-matched'>✓ {s}</span>", unsafe_allow_html=True)

            st.markdown("**Skills to Develop:**")
            missing = row.get("missing_skills", "")
            if missing:
                for s in missing.split(", "):
                    if s:
                        st.markdown(f"<span class='skill-tag skill-tag-missing'>✗ {s}</span>", unsafe_allow_html=True)

elif rec_btn:
    st.info("No matching jobs found for the selected criteria. Try adjusting your filters or skills.")
else:
    st.info("👆 Enter your skills and preferences, then click **Get Job Recommendations**.")
