"""Page 01 – Home  (Premium Dark Charcoal × Emerald redesign)"""
import streamlit as st
import pandas as pd

# ── Hero Banner ──────────────────────────────────────────────────────────────
st.markdown("""
<div class='sp-hero'>
    <div class='sp-hero-icon'>🎯</div>
    <h1>SkillPulse</h1>
    <div class='sp-hero-sub'>AI-Powered Job Market Intelligence</div>
    <div class='sp-hero-desc'>
        Empowering students, freshers and job seekers with data-driven insights into
        job market trends, in-demand skills, salary analysis and personalised career guidance.
    </div>
</div>
""", unsafe_allow_html=True)

df = st.session_state.get("df", pd.DataFrame())

# ── KPI Cards ────────────────────────────────────────────────────────────────
if not df.empty:
    from src.analytics import compute_kpis
    kpis = compute_kpis(df)

    c1, c2, c3, c4 = st.columns(4)
    kpi_data = [
        (c1, "📋", f"{kpis['total_jobs']:,}",      "Total Job Postings"),
        (c2, "🏢", f"{kpis['total_companies']:,}",  "Total Companies"),
        (c3, "🎭", f"{kpis['unique_roles']:,}",     "Unique Roles"),
        (c4, "⚡", kpis.get("top_skill", "N/A"),    "Top Skill"),
    ]
    for col, icon, value, label in kpi_data:
        with col:
            st.markdown(f"""
<div class='kpi-card'>
    <div class='kpi-icon'>{icon}</div>
    <div class='kpi-value'>{value}</div>
    <div class='kpi-label'>{label}</div>
</div>""", unsafe_allow_html=True)
else:
    st.markdown("""
<div class='info-box'>
    👆 No dataset loaded yet. Go to <strong>Dataset Management</strong> to upload a dataset.
</div>""", unsafe_allow_html=True)

st.markdown("<div style='margin:1.2rem 0 0.4rem;'></div>", unsafe_allow_html=True)

# ── Job Market Pulse Section ─────────────────────────────────────────────────
st.markdown("""
<div style='display:flex; align-items:baseline; gap:0.75rem; margin-bottom:0.75rem;'>
    <span class='section-header' style='margin-bottom:0;'>📡 SkillPulse — Job Market Pulse</span>
    <span style='font-size:0.8rem; color:#6e7681;'>Live analytics · ML forecasts · AI insights</span>
</div>
""", unsafe_allow_html=True)

if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data first.")
else:
    # ── Shared helpers ───────────────────────────────────────────────────────
    from collections import Counter
    import numpy as np
    import plotly.graph_objects as go
    from src.forecasting import (
        prepare_time_series, evaluate_data_sufficiency,
        linear_regression_forecast, naive_forecast,
    )
    from src.analytics import top_skills_chart_data

    TOP_N_ROLES   = 8
    TOP_N_SKILLS  = 10

    top_roles_series = df["job_title_norm"].value_counts().head(TOP_N_ROLES)
    top_roles_list   = top_roles_series.index.tolist()

    all_skills_flat = []
    for s in df["required_skills"].dropna():
        all_skills_flat.extend(x.strip() for x in s.replace(";", ",").split(",") if x.strip())
    skill_counter  = Counter(all_skills_flat)
    top_skills_list = [s for s, _ in skill_counter.most_common(TOP_N_SKILLS)]

    PRIORITY_SKILLS = [
        "Python", "SQL", "Machine Learning", "Java", "Generative AI",
        "Docker", "Kubernetes", "AWS", "Azure", "Power BI",
    ]
    ordered_skills = [s for s in PRIORITY_SKILLS if s in skill_counter] + \
                     [s for s in top_skills_list if s not in PRIORITY_SKILLS]

    # Emerald-teal palette — no blue
    PLOT_BG  = "rgba(0,0,0,0)"
    FONT_CLR = "#e6edf3"
    GRID_CLR = "rgba(240,246,252,0.05)"
    COLORS   = [
        "#10b981",  # emerald-500
        "#34d399",  # emerald-400
        "#2dd4bf",  # teal-400
        "#6ee7b7",  # emerald-300
        "#a7f3d0",  # emerald-200
        "#5eead4",  # teal-300
        "#d29922",  # amber
        "#f59e0b",  # yellow
        "#fb923c",  # orange
        "#f472b6",  # pink
    ]

    # ── Tabs ─────────────────────────────────────────────────────────────────
    tab_market, tab_forecast, tab_insights = st.tabs([
        "📊 Current Job Market",
        "📈 Future Demand Forecast",
        "🤖 AI Market Insights",
    ])

    # ── TAB 1 · Current Job Market ────────────────────────────────────────────
    with tab_market:
        col_a, col_b = st.columns([1, 1], gap="medium")

        with col_a:
            st.markdown("#### 🏆 Most Demanded Job Roles")
            role_counts = top_roles_series.reset_index()
            role_counts.columns = ["role", "count"]
            fig_roles = go.Figure(go.Bar(
                x=role_counts["count"],
                y=role_counts["role"],
                orientation="h",
                marker=dict(
                    color=COLORS[:len(role_counts)],
                    line=dict(width=0),
                ),
                text=role_counts["count"],
                textposition="outside",
                textfont=dict(color=FONT_CLR, size=11),
            ))
            fig_roles.update_layout(
                plot_bgcolor=PLOT_BG, paper_bgcolor=PLOT_BG,
                font_color=FONT_CLR, height=320,
                margin=dict(l=0, r=50, t=10, b=0),
                xaxis=dict(showgrid=False, showticklabels=False),
                yaxis=dict(autorange="reversed", tickfont=dict(size=11)),
            )
            st.plotly_chart(fig_roles, use_container_width=True)

        with col_b:
            st.markdown("#### ⚡ Most Demanded Skills")
            top_skills_df = top_skills_chart_data(df, n=12)
            if not top_skills_df.empty:
                fig_skills = go.Figure(go.Bar(
                    x=top_skills_df["count"],
                    y=top_skills_df["skill"],
                    orientation="h",
                    marker=dict(color="#2dd4bf", line=dict(width=0)),
                    text=top_skills_df["pct"].apply(lambda p: f"{p}%"),
                    textposition="outside",
                    textfont=dict(color=FONT_CLR, size=11),
                ))
                fig_skills.update_layout(
                    plot_bgcolor=PLOT_BG, paper_bgcolor=PLOT_BG,
                    font_color=FONT_CLR, height=320,
                    margin=dict(l=0, r=55, t=10, b=0),
                    xaxis=dict(showgrid=False, showticklabels=False),
                    yaxis=dict(autorange="reversed", tickfont=dict(size=11)),
                )
                st.plotly_chart(fig_skills, use_container_width=True)

        # Monthly trend sparkline
        from src.analytics import monthly_job_trends
        trend_df = monthly_job_trends(df)
        if not trend_df.empty:
            st.markdown("#### 📅 Monthly Job Posting Volume")
            fig_trend = go.Figure(go.Scatter(
                x=trend_df["month"], y=trend_df["count"],
                mode="lines+markers",
                line=dict(color="#10b981", width=2.5),
                marker=dict(color="#34d399", size=5),
                fill="tozeroy",
                fillcolor="rgba(16,185,129,0.08)",
            ))
            fig_trend.update_layout(
                plot_bgcolor=PLOT_BG, paper_bgcolor=PLOT_BG,
                font_color=FONT_CLR, height=200,
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(tickangle=-45, tickfont=dict(size=10),
                           showgrid=True, gridcolor=GRID_CLR),
                yaxis=dict(showgrid=True, gridcolor=GRID_CLR,
                           tickfont=dict(size=10)),
            )
            st.plotly_chart(fig_trend, use_container_width=True)

    # ── TAB 2 · Future Demand Forecast ────────────────────────────────────────
    with tab_forecast:
        st.markdown(
            "<span style='font-size:0.8rem; color:#6e7681;'>"
            "Linear Regression model · 80/20 chronological train-test split · "
            "evaluated vs Naive baseline using MAE &amp; RMSE · "
            "solid lines = historical · dashed lines = forecast"
            "</span>",
            unsafe_allow_html=True,
        )

        fc_col1, fc_col2, fc_col3 = st.columns([2, 2, 1])
        with fc_col1:
            forecast_mode = st.radio(
                "Forecast for",
                ["Job Roles", "Skills"],
                horizontal=True,
                key="home_fc_mode",
            )
        with fc_col3:
            fc_periods = st.selectbox(
                "Horizon (months)",
                [3, 4, 5, 6],
                index=0,
                key="home_fc_periods",
            )

        if forecast_mode == "Job Roles":
            with fc_col2:
                selected_roles = st.multiselect(
                    "Select roles",
                    options=top_roles_list,
                    default=top_roles_list[:4],
                    key="home_fc_roles",
                )
            entities       = selected_roles
            entity_label   = "job role"
            use_skill_flag = False
        else:
            with fc_col2:
                selected_skills = st.multiselect(
                    "Select skills",
                    options=ordered_skills,
                    default=ordered_skills[:4],
                    key="home_fc_skills",
                )
            entities       = selected_skills
            entity_label   = "skill"
            use_skill_flag = True

        if not entities:
            st.info(f"Select at least one {entity_label} to display the forecast.")
        else:
            fig_fc = go.Figure()
            metric_rows    = []
            all_hist_months = []
            all_fc_months   = []

            for idx, entity in enumerate(entities):
                colour = COLORS[idx % len(COLORS)]

                if use_skill_flag:
                    monthly_df = prepare_time_series(df, skill=entity)
                else:
                    role_df    = df[df["job_title_norm"] == entity]
                    monthly_df = prepare_time_series(role_df)

                sufficiency = evaluate_data_sufficiency(monthly_df)

                if not sufficiency["sufficient"]:
                    metric_rows.append({
                        "name":   entity,
                        "status": f"⚠️ {sufficiency['reason']}",
                        "mae": "—", "rmse": "—", "trend": "—",
                    })
                    continue

                fig_fc.add_trace(go.Scatter(
                    x=monthly_df["month_str"].tolist(),
                    y=monthly_df["count"].tolist(),
                    name=entity,
                    mode="lines+markers",
                    line=dict(color=colour, width=2),
                    legendgroup=entity,
                    showlegend=True,
                ))
                all_hist_months.extend(monthly_df["month_str"].tolist())

                fc_result = linear_regression_forecast(monthly_df, periods=fc_periods)
                if not fc_result.get("success"):
                    metric_rows.append({
                        "name":   entity,
                        "status": f"⚠️ {fc_result.get('reason', 'Model failed')}",
                        "mae": "—", "rmse": "—", "trend": "—",
                    })
                    continue

                fc_months  = fc_result["future_months"]
                fc_vals    = fc_result["forecast"]

                connect_x = [monthly_df["month_str"].iloc[-1]] + fc_months
                connect_y = [monthly_df["count"].iloc[-1]] + fc_vals

                fig_fc.add_trace(go.Scatter(
                    x=connect_x,
                    y=connect_y,
                    name=f"{entity} (forecast)",
                    mode="lines+markers",
                    line=dict(color=colour, width=2, dash="dash"),
                    marker=dict(symbol="diamond", size=7),
                    legendgroup=entity,
                    showlegend=True,
                ))
                all_fc_months.extend(fc_months)

                mae  = fc_result.get("mae")
                rmse = fc_result.get("rmse")
                metric_rows.append({
                    "name":   entity,
                    "status": "✅ OK",
                    "mae":    f"{mae:.2f}"  if mae  is not None else "N/A",
                    "rmse":   f"{rmse:.2f}" if rmse is not None else "N/A",
                    "trend":  fc_result.get("trend", "—").capitalize(),
                    "slope":  f"{fc_result.get('slope', 0):+.3f}",
                })

            if all_hist_months and all_fc_months:
                boundary = all_hist_months[-1]
                fig_fc.add_shape(
                    type="line",
                    x0=boundary, x1=boundary,
                    y0=0, y1=1,
                    xref="x", yref="paper",
                    line=dict(dash="dot", color="rgba(255,255,255,0.18)", width=1),
                )
                fig_fc.add_annotation(
                    x=boundary, y=1,
                    xref="x", yref="paper",
                    text="← Actual | Forecast →",
                    showarrow=False,
                    xanchor="left",
                    yanchor="top",
                    font=dict(color="#6e7681", size=11),
                    xshift=6,
                )

            fig_fc.update_layout(
                plot_bgcolor=PLOT_BG, paper_bgcolor=PLOT_BG,
                font_color=FONT_CLR, height=400,
                margin=dict(l=0, r=0, t=20, b=0),
                legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h",
                            yanchor="bottom", y=1.02, xanchor="left", x=0),
                xaxis=dict(tickangle=-45, tickfont=dict(size=10),
                           showgrid=True, gridcolor=GRID_CLR),
                yaxis=dict(title="Job Postings",
                           showgrid=True, gridcolor=GRID_CLR),
                hovermode="x unified",
            )
            st.plotly_chart(fig_fc, use_container_width=True)

            if metric_rows:
                st.markdown("**Model Validation Metrics** *(on held-out test set)*")
                metric_df = pd.DataFrame(metric_rows)
                display_cols = [c for c in ["name", "trend", "slope", "mae", "rmse", "status"]
                                if c in metric_df.columns]
                st.dataframe(
                    metric_df[display_cols].rename(columns={
                        "name": "Entity", "trend": "Trend", "slope": "Slope",
                        "mae": "MAE", "rmse": "RMSE", "status": "Status",
                    }),
                    use_container_width=True, hide_index=True,
                )

            with st.expander("ℹ️ Methodology & Limitations"):
                st.markdown("""
**Model:** Linear Regression on monthly aggregated posting counts  
**Split:** 80% chronological train / 20% test  
**Baseline:** Naive (last observed value repeated)  
**Metrics:** MAE and RMSE computed on the held-out test portion  
**Requirements:** ≥ 6 months of data and ≥ 50 total records per entity  
**Limitations:** Linear trend only; real markets are non-linear. External factors (layoffs, new technologies, economic conditions) are not modeled. Forecasts are estimates only — do not use for investment or hiring decisions.
                """)

    # ── TAB 3 · AI Market Insights ────────────────────────────────────────────
    with tab_insights:
        st.markdown("#### 🤖 AI Market Insights")
        st.caption("Automatically generated from your dataset — no statistics are invented.")

        insights = []

        df2 = df.copy()
        df2["posted_date"] = pd.to_datetime(df2["posted_date"], errors="coerce")
        df2 = df2.dropna(subset=["posted_date"])
        recent = pd.DataFrame()
        prior  = pd.DataFrame()

        if not df2.empty:
            max_date = df2["posted_date"].max()
            cutoff   = max_date - pd.DateOffset(months=6)
            cutoff2  = max_date - pd.DateOffset(months=12)
            recent   = df2[df2["posted_date"] > cutoff]
            prior    = df2[(df2["posted_date"] > cutoff2) & (df2["posted_date"] <= cutoff)]

            if len(recent) >= 10 and len(prior) >= 10:
                rec_counts   = recent["job_title_norm"].value_counts()
                prior_counts = prior["job_title_norm"].value_counts()
                common_roles = set(rec_counts.index) & set(prior_counts.index)
                growth = {}
                for r in common_roles:
                    if prior_counts[r] >= 5:
                        growth[r] = (rec_counts[r] - prior_counts[r]) / prior_counts[r] * 100
                if growth:
                    best_role  = max(growth, key=growth.get)
                    best_pct   = growth[best_role]
                    worst_role = min(growth, key=growth.get)
                    worst_pct  = growth[worst_role]
                    insights.append({
                        "icon":  "🚀",
                        "title": "Fastest Growing Role",
                        "body":  (
                            f"**{best_role}** postings grew **{best_pct:+.0f}%** in the last 6 months "
                            f"compared to the previous 6 months. "
                            f"Meanwhile, **{worst_role}** saw the most decline ({worst_pct:+.0f}%)."
                        ),
                    })

        if len(recent) >= 10 and len(prior) >= 10:
            def skill_counts_from(frame):
                counts = Counter()
                for s in frame["required_skills"].dropna():
                    for sk in s.replace(";", ",").split(","):
                        sk = sk.strip()
                        if sk:
                            counts[sk] += 1
                return counts

            rec_sk   = skill_counts_from(recent)
            prior_sk = skill_counts_from(prior)
            sk_growth = {}
            for sk in rec_sk:
                if prior_sk.get(sk, 0) >= 3:
                    sk_growth[sk] = (rec_sk[sk] - prior_sk[sk]) / prior_sk[sk] * 100
            if sk_growth:
                soft = {"Communication", "Teamwork", "Problem Solving", "Leadership", "Adaptability"}
                tech_growth = {k: v for k, v in sk_growth.items() if k not in soft}
                if tech_growth:
                    top_sk     = max(tech_growth, key=tech_growth.get)
                    top_sk_pct = tech_growth[top_sk]
                    top3 = [s for s, _ in rec_sk.most_common(5) if s not in soft][:3]
                    insights.append({
                        "icon":  "⚡",
                        "title": "Emerging & In-Demand Skills",
                        "body":  (
                            f"**{top_sk}** is the fastest-growing technical skill ({top_sk_pct:+.0f}% in 6 months). "
                            f"The most demanded technical skills overall are: **{', '.join(top3)}**."
                        ),
                    })

        if not df2.empty:
            wm = df2["work_mode"].value_counts(normalize=True) * 100
            if not wm.empty:
                top_mode     = wm.index[0]
                top_mode_pct = wm.iloc[0]
                insights.append({
                    "icon":  "🏢",
                    "title": "Hiring Mode Trend",
                    "body":  (
                        f"**{top_mode_pct:.0f}%** of all job postings in the dataset are **{top_mode}** roles. "
                        + (f"Remote and hybrid roles together account for "
                           f"**{wm.get('Remote', 0) + wm.get('Hybrid', 0):.0f}%** of postings."
                           if "Remote" in wm.index or "Hybrid" in wm.index else "")
                    ),
                })

        if top_roles_list and ordered_skills:
            top_role     = top_roles_list[0]
            role_subset  = df[df["job_title_norm"] == top_role]
            role_skills  = Counter()
            for s in role_subset["required_skills"].dropna():
                for sk in s.replace(";", ",").split(","):
                    sk = sk.strip()
                    if sk:
                        role_skills[sk] += 1
            top_role_skills = [s for s, _ in role_skills.most_common(4)]
            if top_role_skills:
                insights.append({
                    "icon":  "🎯",
                    "title": f"Recommended Skills for Top Role: {top_role}",
                    "body":  (
                        f"The most in-demand role in this dataset is **{top_role}** "
                        f"({len(role_subset):,} postings). "
                        f"Key skills to prioritise: **{', '.join(top_role_skills)}**."
                    ),
                })

        import re as _re

        def _md_to_html(text):
            return _re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

        if not insights:
            st.info("Not enough data to generate insights. Upload a larger dataset.")
        else:
            for ins in insights:
                body_html = _md_to_html(ins["body"])
                st.markdown(f"""
<div class='insight-card'>
    <div class='insight-title'>{ins['icon']} {ins['title']}</div>
    <div class='insight-body'>{body_html}</div>
</div>""", unsafe_allow_html=True)

            st.caption(
                "🔍 All insights are derived from the loaded dataset. "
                "No statistics are invented or hard-coded."
            )

# ── Platform Features ─────────────────────────────────────────────────────────
st.markdown("<div style='margin-top:1.4rem;'></div>", unsafe_allow_html=True)
st.markdown("<div class='section-header'>🚀 Platform Features</div>", unsafe_allow_html=True)

features = [
    ("📊", "Market Overview",
     "Interactive dashboards with KPIs, skill trends, industry distribution, and location analysis."),
    ("🔥", "Skill Demand Analytics",
     "NLP-powered extraction of technical and soft skills with demand frequency and growth trends."),
    ("🔍", "Job Explorer",
     "Filter, sort and explore job postings by role, location, industry, experience and salary."),
    ("💰", "Salary Intelligence",
     "Salary distributions, role-wise comparisons, and location-based compensation analysis."),
    ("📄", "Resume Analyzer",
     "Upload your PDF/DOCX resume to extract skills and match against job market requirements."),
    ("🎯", "Skill Gap Analyzer",
     "Identify what skills you're missing for your target role with prioritized recommendations."),
    ("🗺️", "AI Career Roadmap",
     "Personalized learning roadmaps with topics, projects, certifications and weekly schedules."),
    ("💼", "Job Recommendations",
     "TF-IDF + cosine similarity powered job recommendations matched to your skill profile."),
    ("📈", "Demand Forecast",
     "ML-based prediction of future skill demand with MAE/RMSE validated models."),
    ("⚖️", "Role Comparison",
     "Side-by-side comparison of career paths across skills, salaries, and opportunities."),
    ("🤖", "AI Assistant",
     "Conversational market intelligence powered by rule-based analytics or IBM watsonx.ai."),
    ("📥", "Reports & Downloads",
     "Export job market reports, skill analyses, and career roadmaps in CSV, Excel and PDF."),
]

cols = st.columns(3)
for i, (icon, title, desc) in enumerate(features):
    with cols[i % 3]:
        st.markdown(f"""
<div class='feature-card'>
    <div class='feature-icon'>{icon}</div>
    <div class='feature-title'>{title}</div>
    <div class='feature-desc'>{desc}</div>
</div>""", unsafe_allow_html=True)

# ── Quick Actions ─────────────────────────────────────────────────────────────
st.markdown("<div style='margin-top:0.6rem;'></div>", unsafe_allow_html=True)
st.markdown("<div class='section-header'>⚡ Quick Actions</div>", unsafe_allow_html=True)

q1, q2, q3, q4 = st.columns(4)
with q1:
    if st.button("📊 Market Overview", use_container_width=True):
        st.session_state["current_page"] = "📊 Market Overview"
        st.rerun()
with q2:
    if st.button("🎯 Skill Gap Analyzer", use_container_width=True):
        st.session_state["current_page"] = "🎯 Skill Gap Analyzer"
        st.rerun()
with q3:
    if st.button("📄 Resume Analyzer", use_container_width=True):
        st.session_state["current_page"] = "📄 Resume Analyzer"
        st.rerun()
with q4:
    if st.button("📂 Upload Dataset", use_container_width=True):
        st.session_state["current_page"] = "📂 Dataset Management"
        st.rerun()

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class='sp-footer'>
    SkillPulse — AI-Powered Job Market Intelligence &nbsp;·&nbsp;
    CSE Academic Project &nbsp;·&nbsp;
    Built with Python, Streamlit, Scikit-learn &amp; SQLite
</div>
""", unsafe_allow_html=True)
