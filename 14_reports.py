"""Page 14 – Reports and Downloads"""
import streamlit as st
import pandas as pd
from datetime import datetime

st.markdown("## 📥 Reports & Downloads")
st.caption("Generate and download job market intelligence reports in multiple formats.")

df = st.session_state.get("df", pd.DataFrame())

from src.report_generator import (
    generate_csv, generate_excel, generate_pdf_report,
    build_job_market_report, build_skill_demand_report,
    build_salary_report, build_data_quality_report
)

if df.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

# ── Report Selection ─────────────────────────────────────
st.markdown("### 📋 Available Reports")

reports = {
    "📊 Job Market Intelligence Report": "market",
    "🔥 Skill Demand Report": "skill_demand",
    "💰 Salary Analysis Report": "salary",
    "📄 Filtered Job Dataset": "jobs_csv",
    "🔍 Data Quality Report": "quality",
}

sel_report = st.selectbox("Select Report", list(reports.keys()), key="rpt_select")
report_type = reports[sel_report]

# ── Format Selection ──────────────────────────────────────
st.markdown("### 📁 Export Format")
fmt_col1, fmt_col2, fmt_col3 = st.columns(3)
with fmt_col1:
    fmt_csv = st.checkbox("CSV", value=True, key="fmt_csv")
with fmt_col2:
    fmt_excel = st.checkbox("Excel", value=False, key="fmt_excel")
with fmt_col3:
    fmt_pdf = st.checkbox("PDF", value=False, key="fmt_pdf")

# ── Filters ───────────────────────────────────────────────
from src.analytics import get_filter_options, apply_filters

opts = get_filter_options(df)
with st.expander("🔧 Apply Filters to Report"):
    r1, r2, r3 = st.columns(3)
    with r1:
        rpt_loc = st.multiselect("Location", opts["locations"], key="rpt_loc")
    with r2:
        rpt_ind = st.multiselect("Industry", opts["industries"], key="rpt_ind")
    with r3:
        rpt_role = st.multiselect("Job Role", opts["job_roles"], key="rpt_role")

rpt_filters = {}
if rpt_loc: rpt_filters["location"] = rpt_loc
if rpt_ind: rpt_filters["industry"] = rpt_ind
if rpt_role: rpt_filters["job_role"] = rpt_role

df_rpt = apply_filters(df, rpt_filters)

st.caption(f"Report will cover **{len(df_rpt):,}** job postings")
st.caption(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# ── Generate ──────────────────────────────────────────────
if st.button("📊 Generate Report", type="primary", use_container_width=True):
    with st.spinner("Generating report..."):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")

        if report_type == "market":
            content = build_job_market_report(df_rpt, rpt_filters)
            fname = f"job_market_report_{timestamp}"
            preview_dfs = {s["title"]: s.get("table") for s in content["sections"] if s.get("table") is not None}

        elif report_type == "skill_demand":
            content = build_skill_demand_report(df_rpt)
            fname = f"skill_demand_report_{timestamp}"
            preview_dfs = {s["title"]: s.get("table") for s in content["sections"] if s.get("table") is not None}

        elif report_type == "salary":
            content = build_salary_report(df_rpt)
            fname = f"salary_report_{timestamp}"
            preview_dfs = {s["title"]: s.get("table") for s in content["sections"] if s.get("table") is not None}

        elif report_type == "jobs_csv":
            content = None
            fname = f"jobs_filtered_{timestamp}"
            preview_dfs = {"Filtered Jobs": df_rpt}

        elif report_type == "quality":
            # Need original – use current as approximation
            content = build_data_quality_report(df_rpt, df_rpt)
            fname = f"data_quality_report_{timestamp}"
            preview_dfs = {s["title"]: s.get("table") for s in content["sections"] if s.get("table") is not None}

        # ── Show Preview ────────────────────────────────
        st.markdown("---")
        st.markdown("### 👁️ Report Preview")
        for section_title, section_df in preview_dfs.items():
            if section_df is not None and not section_df.empty:
                st.markdown(f"#### {section_title}")
                st.dataframe(section_df.head(10), use_container_width=True, hide_index=True)

        # ── Download Buttons ────────────────────────────
        st.markdown("---")
        st.markdown("### 📥 Download")

        dl_cols = st.columns(3)
        col_idx = 0

        if fmt_csv:
            if report_type == "jobs_csv":
                csv_data = generate_csv(df_rpt, fname)
            elif preview_dfs:
                # Combine first df
                first_df = next(iter(preview_dfs.values()))
                csv_data = generate_csv(first_df if first_df is not None else pd.DataFrame(), fname)
            else:
                csv_data = b""
            with dl_cols[col_idx % 3]:
                st.download_button(
                    f"📥 {fname}.csv",
                    csv_data,
                    f"{fname}.csv",
                    "text/csv",
                    key=f"dl_csv_{timestamp}"
                )
            col_idx += 1

        if fmt_excel and preview_dfs:
            excel_dfs = {k: v for k, v in preview_dfs.items() if v is not None and not v.empty}
            if excel_dfs:
                excel_data = generate_excel(excel_dfs, fname)
                with dl_cols[col_idx % 3]:
                    st.download_button(
                        f"📥 {fname}.xlsx",
                        excel_data,
                        f"{fname}.xlsx",
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key=f"dl_xlsx_{timestamp}"
                    )
                col_idx += 1

        if fmt_pdf and content:
            pdf_data = generate_pdf_report(content, sel_report.lstrip("📊🔥💰📄🔍 "))
            with dl_cols[col_idx % 3]:
                st.download_button(
                    f"📥 {fname}.pdf",
                    pdf_data,
                    f"{fname}.pdf",
                    "application/pdf",
                    key=f"dl_pdf_{timestamp}"
                )

        st.success("✅ Report generated successfully!")

# ── Quick Downloads ───────────────────────────────────────
st.markdown("---")
st.markdown("### ⚡ Quick Downloads")

qd1, qd2, qd3 = st.columns(3)
with qd1:
    csv_all = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download All Jobs (CSV)",
        csv_all,
        "all_jobs.csv",
        "text/csv"
    )
with qd2:
    from src.skill_extraction import compute_skill_demand
    demand = compute_skill_demand(df)
    if not demand.empty:
        st.download_button(
            "📥 Download Skill Demand (CSV)",
            demand.to_csv(index=False).encode("utf-8"),
            "skill_demand.csv",
            "text/csv"
        )
with qd3:
    from src.analytics import salary_by_role
    sal_data = salary_by_role(df)
    if not sal_data.empty:
        st.download_button(
            "📥 Download Salary Data (CSV)",
            sal_data.to_csv(index=False).encode("utf-8"),
            "salary_analysis.csv",
            "text/csv"
        )

st.caption("ℹ️ Reports include generation date, dataset size, and applied filters.")
