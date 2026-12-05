"""Page 04 – Job Explorer"""
import streamlit as st
import pandas as pd

st.markdown("## 🔍 Job Explorer")
st.caption("Filter, sort, search and explore job postings from the dataset.")

df_full = st.session_state.get("df", pd.DataFrame())
if df_full.empty:
    st.warning("No dataset loaded. Go to **Dataset Management** to upload data.")
    st.stop()

from src.analytics import get_filter_options, apply_filters

opts = get_filter_options(df_full)

# ── Filters ───────────────────────────────────────────────
with st.expander("🔧 Search & Filter", expanded=True):
    r1c1, r1c2, r1c3 = st.columns(3)
    with r1c1:
        search_q = st.text_input("🔍 Search (title/company/industry)", key="je_search")
    with r1c2:
        sel_loc = st.multiselect("📍 Location", opts["locations"], key="je_loc")
    with r1c3:
        sel_ind = st.multiselect("🏭 Industry", opts["industries"], key="je_ind")

    r2c1, r2c2, r2c3, r2c4 = st.columns(4)
    with r2c1:
        sel_role = st.multiselect("💼 Job Role", opts["job_roles"], key="je_role")
    with r2c2:
        sel_exp = st.multiselect("📈 Experience", opts["experience_levels"], key="je_exp")
    with r2c3:
        sel_emp = st.multiselect("📋 Employment Type", opts["employment_types"], key="je_emp")
    with r2c4:
        sel_wm = st.multiselect("🌐 Work Mode", opts["work_modes"], key="je_wm")

    # Salary range
    sal = df_full["salary_avg"].dropna()
    sal = sal[sal > 0]
    if not sal.empty:
        sal_min_val, sal_max_val = int(sal.min()), int(sal.max())
        sal_range = st.slider(
            "💰 Salary Range (INR)",
            min_value=sal_min_val, max_value=sal_max_val,
            value=(sal_min_val, sal_max_val), key="je_sal"
        )
    else:
        sal_range = None

filters = {}
if search_q: filters["search"] = search_q
if sel_loc: filters["location"] = sel_loc
if sel_ind: filters["industry"] = sel_ind
if sel_role: filters["job_role"] = sel_role
if sel_exp: filters["experience"] = sel_exp
if sel_emp: filters["employment_type"] = sel_emp
if sel_wm: filters["work_mode"] = sel_wm
if sal_range and not sal.empty:
    filters["salary_min"] = sal_range[0]
    filters["salary_max"] = sal_range[1]

df = apply_filters(df_full, filters)

# ── Summary ───────────────────────────────────────────────
st.markdown(f"**Showing {len(df):,} of {len(df_full):,} jobs**")

c1, c2, c3, c4 = st.columns(4)
with c1:
    sort_col = st.selectbox("Sort by", ["posted_date", "salary_avg", "job_title", "company_name"], key="je_sort")
with c2:
    sort_asc = st.radio("Order", ["Descending", "Ascending"], horizontal=True, key="je_order") == "Ascending"
with c3:
    page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1, key="je_pagesize")
with c4:
    page_num = st.number_input("Page", min_value=1, max_value=max(1, len(df) // page_size + 1),
                                value=1, key="je_page")

# Sort
if sort_col in df.columns:
    df_sorted = df.sort_values(sort_col, ascending=sort_asc, na_position="last")
else:
    df_sorted = df

# Paginate
start = (page_num - 1) * page_size
end = start + page_size
df_page = df_sorted.iloc[start:end]

# ── Display Columns ───────────────────────────────────────
display_cols = [
    "job_title", "company_name", "location_norm", "industry",
    "experience_level", "work_mode", "employment_type",
    "salary_avg", "posted_date"
]
display_cols = [c for c in display_cols if c in df_page.columns]

st.dataframe(
    df_page[display_cols],
    use_container_width=True,
    hide_index=True,
    column_config={
        "job_title": st.column_config.TextColumn("Job Title", width="medium"),
        "company_name": st.column_config.TextColumn("Company", width="medium"),
        "location_norm": st.column_config.TextColumn("Location"),
        "salary_avg": st.column_config.NumberColumn("Avg Salary (₹)", format="₹%.0f"),
        "posted_date": st.column_config.DateColumn("Posted Date"),
    }
)

# ── Detail View ───────────────────────────────────────────
st.markdown("---")
st.markdown("#### 🔎 Job Detail View")
if not df_page.empty:
    job_titles = df_page["job_title"].tolist()
    sel_job_idx = st.selectbox("Select a job to view details", range(len(job_titles)),
                                format_func=lambda x: f"{job_titles[x]} – {df_page.iloc[x].get('company_name', '')}")

    if sel_job_idx is not None:
        job = df_page.iloc[sel_job_idx]
        d1, d2 = st.columns(2)
        with d1:
            st.markdown(f"**Job Title:** {job.get('job_title', 'N/A')}")
            st.markdown(f"**Company:** {job.get('company_name', 'N/A')}")
            st.markdown(f"**Location:** {job.get('location', 'N/A')}")
            st.markdown(f"**Industry:** {job.get('industry', 'N/A')}")
            st.markdown(f"**Experience:** {job.get('experience_level', 'N/A')}")
        with d2:
            st.markdown(f"**Employment Type:** {job.get('employment_type', 'N/A')}")
            st.markdown(f"**Work Mode:** {job.get('work_mode', 'N/A')}")
            st.markdown(f"**Education:** {job.get('education_req', 'N/A')}")
            sal_min = job.get("salary_min")
            sal_max = job.get("salary_max")
            if pd.notna(sal_min) and pd.notna(sal_max):
                st.markdown(f"**Salary:** ₹{sal_min:,.0f} – ₹{sal_max:,.0f} ({job.get('salary_period', '')})")
            st.markdown(f"**Posted:** {job.get('posted_date', 'N/A')}")

        st.markdown("**Required Skills:**")
        skills_str = str(job.get("required_skills", "") or "")
        skills = [s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip()]
        if skills:
            tags = "".join(f"<span class='skill-tag'>{s}</span>" for s in skills)
            st.markdown(f"<div>{tags}</div>", unsafe_allow_html=True)

        url = job.get("application_url") or job.get("job_application_url")
        if url and str(url).startswith("http"):
            st.markdown(f"[🔗 Apply Now]({url})", unsafe_allow_html=False)

        with st.expander("📄 Job Description"):
            st.write(job.get("job_description", "No description available."))

# ── Download ──────────────────────────────────────────────
st.markdown("---")
dl1, dl2 = st.columns(2)
with dl1:
    csv = df[display_cols].to_csv(index=False).encode("utf-8")
    st.download_button("📥 Download Filtered Jobs (CSV)", csv, "filtered_jobs.csv", "text/csv")
with dl2:
    try:
        import io
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            df[display_cols].to_excel(writer, index=False, sheet_name="Jobs")
        st.download_button("📥 Download Filtered Jobs (Excel)",
                           output.getvalue(), "filtered_jobs.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception:
        pass
