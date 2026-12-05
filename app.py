"""
app.py – SkillPulse main entry point with navigation and shared state.
"""
import sys
import os
from pathlib import Path

# Ensure skillpulse package root is in path
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import streamlit as st

st.set_page_config(
    page_title="SkillPulse – AI Job Market Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "SkillPulse – AI-Powered Job Market Intelligence | Academic Project"
    }
)

# ── Load CSS ────────────────────────────────────────
css_path = ROOT / "assets" / "styles.css"
if css_path.exists():
    with open(css_path, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── Initialize DB on first run ───────────────────────
@st.cache_resource
def _init():
    from src.database import init_db
    init_db()
    return True

_init()

# ── Load dataset into session state ─────────────────
def load_data():
    if "df" not in st.session_state or st.session_state.get("df") is None:
        try:
            from src.ingest import get_jobs_dataframe
            df = get_jobs_dataframe()
            st.session_state["df"] = df
        except Exception:
            import pandas as pd
            st.session_state["df"] = pd.DataFrame()

load_data()

# ── Sidebar Navigation ────────────────────────────────
PAGES = {
    "🏠 Home": "pages/01_home.py",
    "📊 Market Overview": "pages/02_market_overview.py",
    "🔥 Skill Demand Analytics": "pages/03_skill_demand.py",
    "🔍 Job Explorer": "pages/04_job_explorer.py",
    "💰 Salary Intelligence": "pages/05_salary_intelligence.py",
    "📄 Resume Analyzer": "pages/06_resume_analyzer.py",
    "🎯 Skill Gap Analyzer": "pages/07_skill_gap.py",
    "🗺️ AI Career Roadmap": "pages/08_career_roadmap.py",
    "💼 Job Recommendations": "pages/09_job_recommendations.py",
    "📈 Future Demand Forecast": "pages/10_forecasting.py",
    "⚖️ Role Comparison": "pages/11_role_comparison.py",
    "🤖 AI Market Assistant": "pages/12_ai_assistant.py",
    "📂 Dataset Management": "pages/13_dataset_management.py",
    "📥 Reports & Downloads": "pages/14_reports.py",
    "ℹ️ About Project": "pages/15_about.py",
}

with st.sidebar:
    # ── Brand ───────────────────────────────────────────────────
    st.markdown("""
    <div style='text-align:center; padding:1.4rem 0 0.8rem;'>
        <div style='font-size:2.4rem; line-height:1; margin-bottom:0.4rem;'>🎯</div>
        <div style='font-size:1.25rem; font-weight:800; letter-spacing:-0.01em;
                    background:linear-gradient(135deg,#34d399,#2dd4bf);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                    background-clip:text;'>SkillPulse</div>
        <div style='font-size:0.72rem; color:#6e7681; letter-spacing:0.04em;
                    text-transform:uppercase; margin-top:2px;'>
            AI Job Market Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Nav section label ───────────────────────────────────────
    st.markdown(
        "<div style='font-size:0.68rem;font-weight:700;letter-spacing:0.1em;"
        "text-transform:uppercase;color:#6e7681;padding:0 0.1rem 0.3rem;'>"
        "Navigation</div>",
        unsafe_allow_html=True,
    )

    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "🏠 Home"

    current = st.session_state.get("current_page", "🏠 Home")
    for page_name in PAGES:
        # Highlight active page with a different label style
        is_active = page_name == current
        label = page_name
        if st.button(label, key=f"nav_{page_name}", use_container_width=True):
            st.session_state["current_page"] = page_name
            st.rerun()

    st.markdown("---")

    # ── Dataset status ──────────────────────────────────────────
    df = st.session_state.get("df")
    if df is not None and not df.empty:
        st.success(f"✅ {len(df):,} jobs loaded")
    else:
        st.warning("⚠️ No dataset loaded")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.session_state.pop("df", None)
        load_data()
        st.rerun()

    st.markdown("---")

    # ── Footer caption ──────────────────────────────────────────
    st.markdown(
        "<div style='font-size:0.7rem;color:#6e7681;text-align:center;padding:0.2rem 0;'>"
        "SkillPulse v1.0 &nbsp;·&nbsp; Academic Project"
        "</div>",
        unsafe_allow_html=True,
    )

# ── Route to current page ─────────────────────────────
current = st.session_state.get("current_page", "🏠 Home")
page_file = ROOT / PAGES.get(current, PAGES["🏠 Home"])

if page_file.exists():
    with open(page_file, encoding="utf-8") as f:
        exec(compile(f.read(), str(page_file), "exec"), {"__file__": str(page_file)})
else:
    st.error(f"Page file not found: {page_file}")
