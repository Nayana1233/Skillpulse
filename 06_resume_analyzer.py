"""Page 06 – Resume Analyzer"""
import streamlit as st
import pandas as pd

st.markdown("## 📄 Resume Analyzer")
st.caption("Upload your resume to extract skills, match against job market data, and get improvement suggestions.")

st.markdown("""
<div class='warning-box'>
    ⚠️ <strong>Privacy Notice:</strong> Uploaded resumes are processed in-memory only and are not stored permanently. 
    Match scores represent skill coverage based on job postings in this dataset, not hiring probability.
</div>
""", unsafe_allow_html=True)

df = st.session_state.get("df", pd.DataFrame())

from src.resume_analyzer import (
    analyze_resume, compare_resume_to_role,
    match_resume_to_jobs, get_resume_suggestions, get_improvement_issues
)
from src.analytics import get_filter_options

# ── Upload ────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Upload Resume (PDF, DOCX, or TXT – max 5MB)",
    type=["pdf", "docx", "doc", "txt"],
    key="resume_upload"
)

# Allow text paste as fallback
with st.expander("✏️ Or paste resume text directly"):
    pasted_text = st.text_area("Paste your resume text here", height=200, key="resume_text_paste")

analysis = None
resume_text_used = ""

if uploaded is not None:
    file_bytes = uploaded.read()
    if len(file_bytes) > 5 * 1024 * 1024:
        st.error("File too large. Maximum size is 5MB.")
    else:
        with st.spinner("Extracting skills from resume..."):
            analysis = analyze_resume(file_bytes, uploaded.name)
        resume_text_used = ""
elif pasted_text.strip():
    with st.spinner("Analyzing pasted text..."):
        analysis = analyze_resume(b"", "pasted.txt", resume_text=pasted_text)
    resume_text_used = pasted_text

if analysis is None:
    st.info("👆 Upload your resume or paste text to get started.")
    st.stop()

if not analysis.get("success"):
    st.error(analysis.get("error", "Could not analyze resume."))
    st.stop()

# Persist analysis in session state so charts survive reruns
st.session_state["_ra_analysis"] = analysis

# ── Extracted Skills ──────────────────────────────────────
st.markdown("---")
st.markdown("### ✅ Extracted Skills")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**🛠️ Technical Skills**")
    tech = analysis.get("technical_skills", [])
    if tech:
        tags = "".join(f"<span class='skill-tag'>{s}</span>" for s in tech)
        st.markdown(f"<div>{tags}</div>", unsafe_allow_html=True)
    else:
        st.info("No technical skills detected.")
    st.caption(f"{len(tech)} technical skills found")

with col2:
    st.markdown("**🤝 Soft Skills**")
    soft = analysis.get("soft_skills", [])
    if soft:
        tags = "".join(f"<span class='skill-tag' style='background:rgba(14,165,201,0.15);color:#0ea5c9;border-color:rgba(14,165,201,0.3);'>{s}</span>" for s in soft)
        st.markdown(f"<div>{tags}</div>", unsafe_allow_html=True)
    else:
        st.info("No soft skills detected.")
    st.caption(f"{len(soft)} soft skills found")

# User editable skills
all_extracted = analysis.get("all_skills", [])
st.markdown("**✏️ Edit/Add Skills (comma-separated)**")
edited_skills_str = st.text_input(
    "Your skills",
    value=", ".join(all_extracted),
    key="edited_skills"
)
user_skills = [s.strip() for s in edited_skills_str.split(",") if s.strip()]

# Resume stats
c1, c2, c3 = st.columns(3)
with c1: st.metric("Total Skills", len(user_skills))
with c2: st.metric("Experience", f"{analysis.get('experience_years', '?')} years" if analysis.get('experience_years') else "Not detected")
with c3: st.metric("Word Count", analysis.get("word_count", 0))

st.markdown("---")

# ── Target Role Comparison ─────────────────────────────────
st.markdown("### 🎯 Compare Against Job Role")

opts = get_filter_options(df) if not df.empty else {"job_roles": []}
all_roles = sorted(set(opts.get("job_roles", [])))

col_role, col_btn = st.columns([3, 1])
with col_role:
    target_role = st.selectbox("Select Target Job Role", [""] + all_roles, key="resume_role")
with col_btn:
    compare_btn = st.button("🔍 Compare", use_container_width=True)

if compare_btn and target_role and not df.empty:
    with st.spinner(f"Comparing against {target_role} requirements..."):
        comparison = compare_resume_to_role(user_skills, df, target_role)
    # Persist so charts survive rerun
    st.session_state["_ra_comparison"] = comparison
else:
    comparison = st.session_state.get("_ra_comparison")

# Clear stored comparison when role changes
if target_role and comparison and comparison.get("target_role") != target_role:
    st.session_state.pop("_ra_comparison", None)
    comparison = None

if comparison and comparison.get("success"):
    cov = comparison["coverage_pct"]
    st.metric("📊 Skill Coverage Score",
              f"{cov}%",
              help="Percentage of required skills you already have. Not a hiring probability.")

    # Progress bar
    bar_color = "#22c55e" if cov >= 70 else "#f59e0b" if cov >= 40 else "#ef4444"
    st.markdown(f"""
    <div class='progress-container'>
        <div class='progress-bar'>
            <div class='progress-fill' style='width:{cov}%; background:{bar_color};'></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    mc, miss_c = st.columns(2)
    with mc:
        st.markdown("**✅ Skills You Have**")
        for item in comparison["matched_skills"]:
            st.markdown(f"<span class='skill-tag skill-tag-matched'>✓ {item['skill']} ({item['demand_pct']}%)</span>",
                        unsafe_allow_html=True)

    with miss_c:
        st.markdown("**❌ Skills to Develop**")
        for item in comparison["missing_skills"][:15]:
            priority_color = "#ef4444" if item["priority"] == "high" else "#f59e0b" if item["priority"] == "medium" else "#94a3b8"
            st.markdown(
                f"<span class='skill-tag' style='background:rgba(239,68,68,0.1);color:{priority_color};border-color:{priority_color}33;'>"
                f"{'🔴' if item['priority']=='high' else '🟡' if item['priority']=='medium' else '⚪'} "
                f"{item['skill']} ({item['demand_pct']}%)</span>",
                unsafe_allow_html=True
            )

    # Suggestions
    suggestions = get_resume_suggestions(analysis, comparison)
    if suggestions:
        st.markdown("---")
        st.markdown("### 💡 Improvement Suggestions")
        for s in suggestions:
            st.markdown(f"- {s}")
elif comparison and not comparison.get("success"):
    st.warning(comparison.get("error"))

# ── Job Matching ──────────────────────────────────────────
st.markdown("---")
st.markdown("### 💼 Matching Job Recommendations")
if not df.empty and user_skills:
    if st.button("🔍 Find Matching Jobs", key="resume_match_btn"):
        with st.spinner("Finding best matching jobs..."):
            matched_jobs = match_resume_to_jobs(user_skills, df, target_role if target_role else None, top_n=10)
        if matched_jobs.empty:
            st.info("No matching jobs found.")
        else:
            st.caption(
                "⚠️ Match scores are based on TF-IDF cosine similarity of skills and descriptions. "
                "They measure relevance, not actual hiring suitability."
            )
            st.dataframe(
                matched_jobs[["job_title", "company_name", "location", "salary_avg",
                              "skill_match_pct", "combined_score", "matched_skills"]],
                use_container_width=True, hide_index=True,
                column_config={
                    "salary_avg": st.column_config.NumberColumn("Salary (₹)", format="₹%.0f"),
                    "skill_match_pct": st.column_config.ProgressColumn("Skill Match %", min_value=0, max_value=100),
                }
            )
else:
    st.info("Add skills and load a dataset to find matching jobs.")

# ═══════════════════════════════════════════════════════════
# ── VISUALIZATIONS ─────────────────────────────────────────
# ═══════════════════════════════════════════════════════════
try:
    import plotly.graph_objects as go
    _plotly_ok = True
except ImportError:
    _plotly_ok = False

if not _plotly_ok:
    st.info("Install plotly (`pip install plotly`) to enable the interactive skill charts.")
    st.stop()

# Shared Plotly layout defaults aligned with the SkillPulse dark theme
_LAYOUT_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="'Inter', 'Segoe UI', sans-serif", color="#e2e8f0", size=12),
    margin=dict(l=10, r=10, t=40, b=10),
)

# ── Chart 1 · Matched vs Missing Skills ───────────────────
if comparison and comparison.get("success"):
    st.markdown("---")
    st.markdown("### 📊 Visualization 1 · Matched vs Missing Skills")
    st.caption(f"Top skills required for **{comparison['target_role']}** — green = you have it, red = you don't.")

    matched  = comparison.get("matched_skills", [])
    missing  = comparison.get("missing_skills", [])

    # Build combined list (matched first, then missing) capped at 20 items
    chart_items = []
    for item in matched[:10]:
        chart_items.append({"skill": item["skill"], "demand_pct": item["demand_pct"], "type": "Matched"})
    for item in missing[:10]:
        chart_items.append({"skill": item["skill"], "demand_pct": item["demand_pct"],
                             "type": f"Missing ({item['priority'].title()} priority)"})

    if chart_items:
        skills_labels = [i["skill"] for i in chart_items]
        demand_vals   = [i["demand_pct"] for i in chart_items]
        bar_colors    = [
            "#22c55e" if i["type"] == "Matched"
            else "#ef4444" if "High" in i["type"]
            else "#f59e0b" if "Medium" in i["type"]
            else "#94a3b8"
            for i in chart_items
        ]
        hover_texts = [
            f"<b>{i['skill']}</b><br>Demanded by {i['demand_pct']}% of postings<br>Status: {i['type']}"
            for i in chart_items
        ]

        fig1 = go.Figure(go.Bar(
            x=demand_vals,
            y=skills_labels,
            orientation="h",
            marker=dict(color=bar_colors, line=dict(width=0)),
            hovertext=hover_texts,
            hoverinfo="text",
            text=[f"{v}%" for v in demand_vals],
            textposition="outside",
            textfont=dict(size=11, color="#94a3b8"),
        ))
        fig1.update_layout(
            **_LAYOUT_BASE,
            height=max(300, len(chart_items) * 32),
            xaxis=dict(
                title="% of job postings requiring this skill",
                range=[0, 110],
                gridcolor="rgba(255,255,255,0.08)",
                ticksuffix="%",
            ),
            yaxis=dict(
                autorange="reversed",
                tickfont=dict(size=11),
                gridcolor="rgba(255,255,255,0.05)",
            ),
        )
        # Legend via invisible scatter traces
        for label, colour in [
            ("Matched ✓", "#22c55e"),
            ("Missing – High", "#ef4444"),
            ("Missing – Medium", "#f59e0b"),
            ("Missing – Low", "#94a3b8"),
        ]:
            fig1.add_trace(go.Scatter(
                x=[None], y=[None], mode="markers",
                marker=dict(symbol="square", size=10, color=colour),
                name=label,
                showlegend=True,
            ))
        fig1.update_layout(
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02,
                xanchor="right", x=1,
                font=dict(size=11, color="#94a3b8"),
            )
        )
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No skill match data available to chart. Run a role comparison first.")

# ── Chart 2 · Skill Category Gap Analysis ─────────────────
st.markdown("---")
st.markdown("### 📊 Visualization 2 · Skill Category Gap Analysis")
st.caption("How well does your resume cover the five core skill domains?")

# Domain → canonical skill names (subset of skills.json)
_DOMAIN_SKILLS = {
    "Programming": [
        "Python", "Java", "C++", "C", "C#", "JavaScript", "TypeScript",
        "Go", "Rust", "Kotlin", "Swift", "R", "Scala", "MATLAB",
    ],
    "Database": [
        "SQL", "MySQL", "PostgreSQL", "MongoDB", "Redis", "Cassandra",
        "Oracle", "SQLite", "NoSQL", "DynamoDB",
    ],
    "Web / DevOps": [
        "React", "Angular", "Vue.js", "Node.js", "Django", "Flask",
        "FastAPI", "Spring", "REST API", "GraphQL",
        "Docker", "Kubernetes", "Terraform", "Ansible", "CI/CD",
        "Jenkins", "DevOps", "Git", "GitHub", "GitLab",
    ],
    "AI / ML": [
        "Machine Learning", "Deep Learning", "Generative AI", "NLP",
        "Natural Language Processing", "Computer Vision",
        "TensorFlow", "PyTorch", "Keras", "Scikit-learn",
        "XGBoost", "LightGBM", "Pandas", "NumPy", "SciPy",
        "NLTK", "spaCy", "Hugging Face", "OpenCV",
    ],
    "Cloud": [
        "AWS", "Azure", "GCP", "Google Cloud", "Cloud Computing",
    ],
}

resume_skill_set = {s.lower() for s in user_skills}

domain_data = []
for domain, domain_skills in _DOMAIN_SKILLS.items():
    total  = len(domain_skills)
    have   = sum(1 for s in domain_skills if s.lower() in resume_skill_set)
    gap    = total - have
    pct    = round(have / total * 100, 1)
    domain_data.append({
        "domain": domain,
        "have": have,
        "gap": gap,
        "total": total,
        "pct": pct,
    })

if domain_data:
    domains   = [d["domain"] for d in domain_data]
    have_vals = [d["have"]   for d in domain_data]
    gap_vals  = [d["gap"]    for d in domain_data]
    hover_have = [
        f"<b>{d['domain']}</b><br>✅ You have: {d['have']}/{d['total']} ({d['pct']}%)"
        for d in domain_data
    ]
    hover_gap = [
        f"<b>{d['domain']}</b><br>❌ Missing: {d['gap']}/{d['total']}"
        for d in domain_data
    ]

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        name="Skills You Have",
        x=domains,
        y=have_vals,
        marker_color="#3b82f6",
        hovertext=hover_have,
        hoverinfo="text",
        text=have_vals,
        textposition="inside",
        textfont=dict(color="#ffffff", size=12),
    ))
    fig2.add_trace(go.Bar(
        name="Skill Gaps",
        x=domains,
        y=gap_vals,
        marker_color="rgba(239,68,68,0.55)",
        marker_line=dict(color="#ef4444", width=1),
        hovertext=hover_gap,
        hoverinfo="text",
        text=gap_vals,
        textposition="inside",
        textfont=dict(color="#fecaca", size=12),
    ))
    fig2.update_layout(
        **_LAYOUT_BASE,
        barmode="stack",
        height=380,
        xaxis=dict(tickfont=dict(size=12), gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(
            title="Number of skills",
            gridcolor="rgba(255,255,255,0.08)",
        ),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            font=dict(size=11, color="#94a3b8"),
        ),
    )
    # Percentage annotations above each stack
    for d in domain_data:
        fig2.add_annotation(
            x=d["domain"], y=d["total"] + 0.3,
            text=f"{d['pct']}%",
            showarrow=False,
            font=dict(size=11, color="#94a3b8"),
            yshift=4,
        )
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Percentage labels show your coverage of that domain's tracked skills.")

# ── Chart 3 · Resume Improvement Analysis ─────────────────
st.markdown("---")
st.markdown("### 📊 Visualization 3 · Resume Improvement Analysis")
st.caption("Status of key resume sections based on what was detected in your document.")

_stored_analysis = st.session_state.get("_ra_analysis", analysis)
_stored_comp     = st.session_state.get("_ra_comparison")
issues = get_improvement_issues(_stored_analysis, _stored_comp)

if issues:
    STATUS_COLOR = {
        "missing":    "#ef4444",
        "needs_work": "#f59e0b",
        "ok":         "#22c55e",
    }
    STATUS_LABEL = {
        "missing":    "Missing / Critical",
        "needs_work": "Needs Work",
        "ok":         "Complete",
    }

    sections   = [i["section"] for i in issues]
    severities = [max(i["severity"], 0) for i in issues]   # 0–3
    colors     = [STATUS_COLOR[i["status"]] for i in issues]
    hover_txts = [
        f"<b>{i['section']}</b><br>{i['issue']}<br>Status: {STATUS_LABEL[i['status']]}"
        for i in issues
    ]

    fig3 = go.Figure(go.Bar(
        x=sections,
        y=severities,
        marker=dict(
            color=colors,
            line=dict(width=0),
        ),
        hovertext=hover_txts,
        hoverinfo="text",
        text=[STATUS_LABEL[i["status"]] for i in issues],
        textposition="outside",
        textfont=dict(size=10, color="#94a3b8"),
    ))
    fig3.update_layout(
        **_LAYOUT_BASE,
        height=360,
        yaxis=dict(
            title="Severity (0 = complete, 3 = critical)",
            range=[0, 4],
            tickvals=[0, 1, 2, 3],
            ticktext=["0 – OK", "1 – Low", "2 – Medium", "3 – High"],
            gridcolor="rgba(255,255,255,0.08)",
        ),
        xaxis=dict(tickfont=dict(size=11), gridcolor="rgba(255,255,255,0.05)"),
    )
    # Reference line at severity = 0
    fig3.add_hline(
        y=0.5, line_dash="dot",
        line_color="rgba(255,255,255,0.15)",
        annotation_text="All good above 0",
        annotation_font_color="#64748b",
        annotation_position="bottom right",
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Summary counts below chart
    n_missing = sum(1 for i in issues if i["status"] == "missing")
    n_work    = sum(1 for i in issues if i["status"] == "needs_work")
    n_ok      = sum(1 for i in issues if i["status"] == "ok")
    s1, s2, s3 = st.columns(3)
    with s1: st.metric("🔴 Critical / Missing", n_missing)
    with s2: st.metric("🟡 Needs Work", n_work)
    with s3: st.metric("🟢 Complete", n_ok)
