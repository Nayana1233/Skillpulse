"""Page 08 – AI Career Roadmap"""
import streamlit as st
import pandas as pd

st.markdown("## 🗺️ AI Career Roadmap Generator")
st.caption("Get a personalized learning roadmap based on your skill gaps and target role.")

from src.career_roadmap import generate_roadmap, get_available_career_paths
from src.skill_extraction import TECHNICAL_SKILLS, SOFT_SKILLS

# ── Pre-fill from skill gap if available ─────────────────
prev_gap = st.session_state.get("gap_result", {})
prev_role = st.session_state.get("roadmap_role", "")
prev_skills = st.session_state.get("roadmap_skills", [])
prev_missing = st.session_state.get("roadmap_missing", [])

# ── User Input ────────────────────────────────────────────
st.markdown("### 🎯 Configure Your Roadmap")

avail_paths = get_available_career_paths()
all_roles = sorted(set(avail_paths + (st.session_state.get("df", pd.DataFrame()).get("job_title", pd.Series()).unique().tolist() if not st.session_state.get("df", pd.DataFrame()).empty else [])))

col1, col2 = st.columns(2)
with col1:
    # Default to previous role if available
    default_idx = 0
    if prev_role in avail_paths:
        default_idx = avail_paths.index(prev_role)
    target_role = st.selectbox("🎯 Target Career Role", avail_paths, index=default_idx, key="cr_role")

with col2:
    experience = st.selectbox("📈 Your Experience Level",
                               ["Entry", "Mid", "Senior"], key="cr_exp")

# Current skills
st.markdown("**🛠️ Your Current Skills**")
default_skills = prev_skills if prev_skills else []
current_skills_str = st.text_input(
    "Current skills (comma-separated)",
    value=", ".join(default_skills),
    key="cr_current_skills"
)
current_skills = [s.strip() for s in current_skills_str.split(",") if s.strip()]

# Missing skills
st.markdown("**❌ Skills You Want to Focus On** (optional – auto-filled from Skill Gap Analyzer)")
default_missing = prev_missing if prev_missing else []
missing_skills_str = st.text_input(
    "Missing/focus skills (comma-separated)",
    value=", ".join(default_missing),
    key="cr_missing_skills"
)
focus_skills = [s.strip() for s in missing_skills_str.split(",") if s.strip()]

generate_btn = st.button("🗺️ Generate My Roadmap", type="primary", use_container_width=True)

if generate_btn:
    with st.spinner(f"Generating personalized roadmap for {target_role}..."):
        roadmap = generate_roadmap(
            target_role=target_role,
            missing_skills=focus_skills,
            experience_level=experience,
            current_skills=current_skills
        )

    if not roadmap.get("success"):
        st.error("Could not generate roadmap.")
        st.stop()

    st.session_state["last_roadmap"] = roadmap

# Display roadmap if available
roadmap = st.session_state.get("last_roadmap")
if not roadmap:
    st.info("👆 Configure your profile and click **Generate My Roadmap** to get started.")
    st.stop()

st.markdown("---")
st.markdown(f"## 🗺️ Learning Roadmap: {roadmap['role']}")
st.markdown(f"*{roadmap.get('description', '')}*")

c1, c2, c3 = st.columns(3)
with c1: st.metric("⏱️ Estimated Duration", f"{roadmap.get('estimated_weeks', '?')} weeks")
with c2: st.metric("🎯 Experience Level", roadmap.get("experience_level", ""))
with c3: st.metric("📚 Total Topics", len(roadmap.get("beginner_topics", [])) + len(roadmap.get("intermediate_topics", [])) + len(roadmap.get("advanced_topics", [])))

# ── Learning Phases ───────────────────────────────────────
st.markdown("---")
tab_beg, tab_mid, tab_adv = st.tabs(["🌱 Beginner", "🔥 Intermediate", "🚀 Advanced"])

def render_topics(topics):
    if not topics:
        st.info("No topics at this level.")
        return
    for t in topics:
        already = t.get("already_known", False)
        priority = t.get("priority", "normal")
        icon = "✅" if already else ("🔴" if priority == "high" else "📌")
        status = " *(Already known)*" if already else (" ⭐ **High Priority**" if priority == "high" else "")
        st.markdown(f"""
        <div class='roadmap-step' style='{"opacity:0.5;" if already else ""}'>
            <span style='margin-right:8px;'>{icon}</span>
            <strong>{t.get('topic', '')}</strong>{status}
            <span class='roadmap-week' style='float:right;'>~{t.get('duration_weeks', 2)} weeks</span>
        </div>
        """, unsafe_allow_html=True)

with tab_beg:
    render_topics(roadmap.get("beginner_topics", []))
with tab_mid:
    render_topics(roadmap.get("intermediate_topics", []))
with tab_adv:
    render_topics(roadmap.get("advanced_topics", []))

# ── Weekly Schedule ───────────────────────────────────────
st.markdown("---")
st.markdown("### 📅 12-Week Learning Schedule")
schedule = roadmap.get("weekly_schedule", [])
if schedule:
    for item in schedule:
        with st.container():
            w, f, h, a = item["week"], item["focus"], item.get("hours_per_day", 2), item.get("activity", "")
            st.markdown(f"""
            <div class='roadmap-step'>
                <div class='roadmap-week'>Week {w}</div>
                <strong>{f}</strong> – {a}
                <span style='float:right;color:#94a3b8;font-size:0.8rem;'>{h}h/day</span>
            </div>
            """, unsafe_allow_html=True)
else:
    st.info("No weekly schedule available for this roadmap.")

# ── Projects ──────────────────────────────────────────────
st.markdown("---")
pj_col, cert_col = st.columns(2)
with pj_col:
    st.markdown("### 🛠️ Recommended Projects")
    for p in roadmap.get("projects", []):
        st.markdown(f"- 📁 {p}")

with cert_col:
    st.markdown("### 🏆 Certifications")
    for c in roadmap.get("certifications", []):
        st.markdown(f"- 🎓 {c}")

# ── Learning Resources ────────────────────────────────────
st.markdown("---")
st.markdown("### 📚 Learning Resources")
resources = roadmap.get("resources", [])
if resources:
    for r in resources:
        type_badge = "🆓 Free" if r.get("type") == "free" else "💰 Paid" if r.get("type") == "paid" else "🔓 Freemium"
        st.markdown(f"- **{r.get('name', '')}** | {type_badge}")
st.caption("⚠️ Verify resource availability and pricing on the respective platforms before enrollment.")

# ── Interview Prep ────────────────────────────────────────
st.markdown("---")
st.markdown("### 🎤 Interview Preparation Topics")
for topic in roadmap.get("interview_topics", []):
    st.markdown(f"- 💬 {topic}")

# ── Disclaimer ────────────────────────────────────────────
st.markdown("---")
st.info(roadmap.get("disclaimer", ""))

# ── Download ──────────────────────────────────────────────
roadmap_text = f"""AI Career Roadmap: {roadmap['role']}
Experience Level: {roadmap['experience_level']}
Estimated Duration: {roadmap.get('estimated_weeks', '?')} weeks

BEGINNER TOPICS:
{chr(10).join('- ' + t['topic'] + f" (~{t['duration_weeks']} weeks)" for t in roadmap.get('beginner_topics', []))}

INTERMEDIATE TOPICS:
{chr(10).join('- ' + t['topic'] + f" (~{t['duration_weeks']} weeks)" for t in roadmap.get('intermediate_topics', []))}

ADVANCED TOPICS:
{chr(10).join('- ' + t['topic'] + f" (~{t['duration_weeks']} weeks)" for t in roadmap.get('advanced_topics', []))}

RECOMMENDED PROJECTS:
{chr(10).join('- ' + p for p in roadmap.get('projects', []))}

CERTIFICATIONS:
{chr(10).join('- ' + c for c in roadmap.get('certifications', []))}

INTERVIEW TOPICS:
{chr(10).join('- ' + t for t in roadmap.get('interview_topics', []))}
"""
st.download_button(
    "📥 Download Roadmap (TXT)",
    roadmap_text.encode("utf-8"),
    f"roadmap_{roadmap['role'].replace(' ', '_')}.txt",
    "text/plain"
)
