"""Page 13 – Dataset Management"""
import streamlit as st
import pandas as pd
import os
from pathlib import Path
from datetime import datetime

st.markdown("## 📂 Dataset Management")
st.caption("Upload, manage and inspect job market datasets.")

from src.ingest import (
    ingest_dataframe, ingest_file, load_raw_dataframe,
    auto_map_columns, STANDARD_COLUMNS, get_jobs_dataframe
)
from src.database import get_db_stats, init_db
from src.automation import generate_automation_report, run_data_validation, refresh_data

# ── Tabs ──────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload Dataset", "🔄 Refresh & Automation", "📊 Database Status", "🔍 Data Quality"])

# ───────────────────────────────────────────────────────────
# TAB 1: Upload
# ───────────────────────────────────────────────────────────
with tab1:
    st.markdown("### 📤 Upload a New Dataset")
    st.caption("Supported formats: CSV, Excel (.xlsx/.xls) | Max size: 50MB")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["csv", "xlsx", "xls"],
        key="dm_upload"
    )

    if uploaded_file:
        # Save temporarily
        import tempfile
        suffix = Path(uploaded_file.name).suffix
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        try:
            df_preview = load_raw_dataframe(tmp_path)
            st.markdown(f"**Preview:** {len(df_preview):,} rows × {len(df_preview.columns)} columns")
            st.dataframe(df_preview.head(5), use_container_width=True)

            # Column mapping
            with st.expander("🗂️ Column Mapping (auto-detected, edit if needed)"):
                auto_map = auto_map_columns(list(df_preview.columns))
                st.markdown("**Auto-detected mappings:**")
                for orig, std in auto_map.items():
                    st.markdown(f"- `{orig}` → `{std}`")

                unmapped = [c for c in df_preview.columns if c not in auto_map]
                if unmapped:
                    st.caption(f"Unmapped columns (will be ignored): {', '.join(unmapped)}")

            # Ingest button
            if st.button("⚡ Ingest Dataset", type="primary", use_container_width=True):
                with st.spinner("Cleaning and ingesting data..."):
                    result = ingest_file(tmp_path)

                if result.get("success"):
                    st.success(f"✅ Dataset ingested successfully!")
                    c1, c2, c3, c4 = st.columns(4)
                    with c1: st.metric("Original Rows", result.get("original_rows", 0))
                    with c2: st.metric("Inserted Jobs", result.get("inserted_jobs", 0))
                    with c3: st.metric("Duplicates Removed", result.get("duplicates_removed", 0))
                    with c4: st.metric("Skills Stored", result.get("skills_inserted", 0))

                    # Reload session data
                    st.session_state["df"] = get_jobs_dataframe()
                    st.session_state.pop("last_roadmap", None)
                    st.session_state.pop("last_comparison", None)

                    with st.expander("📋 Cleaning Statistics"):
                        st.json(result.get("cleaning_stats", {}))

                    if result.get("errors"):
                        with st.expander("⚠️ Errors (first 10)"):
                            for e in result["errors"]:
                                st.text(e)
                else:
                    st.error(f"Ingestion failed: {result.get('message', 'Unknown error')}")
        finally:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

    # ── Demo Dataset ──────────────────────────────────────
    st.markdown("---")
    st.markdown("### 📦 Load Demo Dataset")
    st.caption("Load the SkillPulse demonstration dataset to explore all features.")

    demo_path = Path(__file__).parent.parent / "data" / "demo" / "SkillPulse_Demo.csv"
    root_demo = Path(__file__).parent.parent.parent / "SkillPulse_Updated_Dataset.csv"

    if st.button("🚀 Load Demo Dataset", use_container_width=True):
        # Try demo folder first, then root
        source = None
        if demo_path.exists():
            source = str(demo_path)
        elif root_demo.exists():
            source = str(root_demo)

        if source:
            with st.spinner("Loading demo dataset..."):
                result = ingest_file(source)
            if result.get("success"):
                st.success(f"✅ Demo dataset loaded! {result.get('inserted_jobs', 0)} jobs ingested.")
                st.session_state["df"] = get_jobs_dataframe()
                st.rerun()
            else:
                st.error(f"Failed: {result.get('message', 'Unknown error')}")
        else:
            st.error("Demo dataset not found. Please upload a dataset manually.")

# ───────────────────────────────────────────────────────────
# TAB 2: Refresh
# ───────────────────────────────────────────────────────────
with tab2:
    st.markdown("### 🔄 Data Refresh")

    if st.button("🔄 Refresh Data Now", type="primary", use_container_width=True):
        with st.spinner("Running refresh pipeline..."):
            result = refresh_data()
        if result.get("success"):
            st.success("✅ Data refresh completed successfully!")
            st.session_state["df"] = get_jobs_dataframe()
        else:
            st.error("Refresh failed. Previous data has been preserved.")

        st.markdown("**Steps:**")
        for step in result.get("steps", []):
            icon = "✅" if step["status"] == "ok" else "❌"
            st.markdown(f"{icon} **{step['step']}**: {step['message']}")

    st.markdown("---")
    st.markdown("### 📋 Ingestion History")
    auto_report = generate_automation_report()
    runs = auto_report.get("ingestion_runs", [])
    if runs:
        st.dataframe(pd.DataFrame(runs), use_container_width=True, hide_index=True)
    else:
        st.info("No ingestion runs recorded yet.")

    st.markdown("---")
    st.markdown("### ⏰ Scheduled Refresh")
    st.markdown("""
    **Windows Task Scheduler:**
    ```
    python -m skillpulse.scripts.refresh_script
    ```
    
    **Linux/Mac Cron (daily at midnight):**
    ```
    0 0 * * * cd /path/to/SkillPulse && python -m skillpulse.scripts.refresh_script
    ```
    
    Create a `.env` file with `AUTO_REFRESH_SOURCE=/path/to/your/dataset.csv` for automated ingestion.
    """)

# ───────────────────────────────────────────────────────────
# TAB 3: Database Status
# ───────────────────────────────────────────────────────────
with tab3:
    st.markdown("### 📊 Database Status")
    if st.button("🔍 Check Database", key="dm_db_check"):
        stats = get_db_stats()
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1: st.metric("Jobs", f"{stats.get('jobs', 0):,}")
        with c2: st.metric("Companies", f"{stats.get('companies', 0):,}")
        with c3: st.metric("Skills", f"{stats.get('skills', 0):,}")
        with c4: st.metric("Job-Skill Links", f"{stats.get('job_skills', 0):,}")
        with c5: st.metric("Ingestion Runs", f"{stats.get('ingestion_runs', 0):,}")

        db_path = Path(__file__).parent.parent / "data" / "skillpulse.db"
        if db_path.exists():
            size_kb = db_path.stat().st_size / 1024
            st.caption(f"Database path: `{db_path}` | Size: {size_kb:.1f} KB")
        else:
            st.caption("Database not yet created. Upload a dataset to initialize.")

    st.markdown("---")
    st.markdown("### 🗂️ Current Session Data")
    df_session = st.session_state.get("df", pd.DataFrame())
    st.metric("Loaded Jobs", f"{len(df_session):,}")
    if not df_session.empty:
        st.markdown("**Column Names:**")
        st.write(list(df_session.columns))

        if st.button("🔄 Reload from Database", key="dm_reload"):
            st.session_state["df"] = get_jobs_dataframe()
            st.rerun()

# ───────────────────────────────────────────────────────────
# TAB 4: Data Quality
# ───────────────────────────────────────────────────────────
with tab4:
    st.markdown("### 🔍 Data Quality Check")
    df_check = st.session_state.get("df", pd.DataFrame())

    if df_check.empty:
        st.info("No data loaded. Upload a dataset first.")
    else:
        validation = run_data_validation(df_check)
        if validation["valid"]:
            st.success(f"✅ Data quality OK – {validation['total_records']:,} records checked")
        else:
            st.warning(f"⚠️ Quality issues found in {validation['total_records']:,} records")
            for issue in validation.get("issues", []):
                st.markdown(f"- ⚠️ {issue}")

        c1, c2, c3 = st.columns(3)
        with c1: st.metric("Total Records", f"{validation['total_records']:,}")
        with c2: st.metric("Salary Coverage", f"{validation.get('salary_coverage_pct', 0):.1f}%")
        with c3: st.metric("Status", "✅ OK" if validation["valid"] else "⚠️ Issues")

        st.markdown("---")
        st.markdown("### 📉 Missing Value Analysis")
        null_pct = (df_check.isnull().mean() * 100).round(2).reset_index()
        null_pct.columns = ["Column", "Missing %"]
        null_pct = null_pct[null_pct["Missing %"] > 0].sort_values("Missing %", ascending=False)
        if not null_pct.empty:
            st.dataframe(null_pct, use_container_width=True, hide_index=True,
                         column_config={"Missing %": st.column_config.ProgressColumn("Missing %", min_value=0, max_value=100)})
        else:
            st.success("No missing values in the loaded dataset.")
