"""
analytics.py – All analytics computations: KPIs, charts, filters, comparisons.
"""
import pandas as pd
import numpy as np
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


# ─── Filtering ───────────────────────────────────────────────────────────────

def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    """Apply a dict of filter conditions to a DataFrame."""
    if df.empty:
        return df
    result = df.copy()

    if filters.get("location") and filters["location"] != "All":
        locs = filters["location"] if isinstance(filters["location"], list) else [filters["location"]]
        result = result[result["location_norm"].isin(locs) | result["location"].isin(locs)]

    if filters.get("industry") and filters["industry"] != "All":
        inds = filters["industry"] if isinstance(filters["industry"], list) else [filters["industry"]]
        result = result[result["industry"].isin(inds)]

    if filters.get("job_role") and filters["job_role"] != "All":
        roles = filters["job_role"] if isinstance(filters["job_role"], list) else [filters["job_role"]]
        result = result[result["job_title_norm"].isin(roles) | result["job_title"].isin(roles)]

    if filters.get("experience") and filters["experience"] != "All":
        exps = filters["experience"] if isinstance(filters["experience"], list) else [filters["experience"]]
        result = result[result["experience_level"].str.lower().isin([e.lower() for e in exps])]

    if filters.get("employment_type") and filters["employment_type"] != "All":
        emps = filters["employment_type"] if isinstance(filters["employment_type"], list) else [filters["employment_type"]]
        result = result[result["employment_type"].str.lower().isin([e.lower() for e in emps])]

    if filters.get("work_mode") and filters["work_mode"] != "All":
        modes = filters["work_mode"] if isinstance(filters["work_mode"], list) else [filters["work_mode"]]
        result = result[result["work_mode"].str.lower().isin([m.lower() for m in modes])]

    if filters.get("salary_min") is not None:
        result = result[result["salary_avg"].fillna(0) >= filters["salary_min"]]

    if filters.get("salary_max") is not None:
        result = result[result["salary_avg"].fillna(float("inf")) <= filters["salary_max"]]

    if filters.get("date_from"):
        result = result[pd.to_datetime(result["posted_date"], errors="coerce") >= pd.to_datetime(filters["date_from"])]

    if filters.get("date_to"):
        result = result[pd.to_datetime(result["posted_date"], errors="coerce") <= pd.to_datetime(filters["date_to"])]

    if filters.get("search"):
        q = filters["search"].lower()
        mask = (
            result["job_title"].str.lower().str.contains(q, na=False) |
            result["company_name"].str.lower().str.contains(q, na=False) |
            result["industry"].str.lower().str.contains(q, na=False)
        )
        result = result[mask]

    return result


# ─── KPI Calculations ─────────────────────────────────────────────────────────

def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute dashboard KPI values."""
    if df.empty:
        return {
            "total_jobs": 0, "total_companies": 0, "unique_roles": 0,
            "unique_skills": 0, "top_skill": "N/A", "top_location": "N/A",
            "avg_salary": None, "median_salary": None, "last_updated": "N/A"
        }

    # Skills from required_skills field
    all_skills = []
    for _, row in df.iterrows():
        skills_str = str(row.get("required_skills", "") or "")
        parts = [s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip()]
        all_skills.extend(parts)

    from collections import Counter
    skill_counts = Counter(all_skills)

    # Salary stats only for comparable currencies
    salary_df = df[df["salary_avg"].notna() & (df["salary_avg"] > 0)]

    # Last updated
    dates = pd.to_datetime(df["posted_date"], errors="coerce").dropna()
    last_updated = dates.max().strftime("%Y-%m-%d") if not dates.empty else "N/A"

    location_col = "location_norm" if "location_norm" in df.columns else "location"
    top_loc_series = df[location_col].value_counts()

    return {
        "total_jobs": len(df),
        "total_companies": df["company_name"].nunique(),
        "unique_roles": df["job_title"].nunique(),
        "unique_skills": len(set(all_skills)),
        "top_skill": skill_counts.most_common(1)[0][0] if skill_counts else "N/A",
        "top_location": top_loc_series.index[0] if not top_loc_series.empty else "N/A",
        "avg_salary": round(salary_df["salary_avg"].mean(), 0) if not salary_df.empty else None,
        "median_salary": round(salary_df["salary_avg"].median(), 0) if not salary_df.empty else None,
        "last_updated": last_updated
    }


# ─── Chart Data Generators ────────────────────────────────────────────────────

def top_skills_chart_data(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Return top N skills by job count."""
    from collections import Counter
    counts = Counter()
    total = len(df)
    for _, row in df.iterrows():
        skills_str = str(row.get("required_skills", "") or "")
        job_skills = set(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())
        for s in job_skills:
            counts[s] += 1
    records = [{"skill": k, "count": v, "pct": round(v/total*100, 1)} for k, v in counts.most_common(n)]
    return pd.DataFrame(records)


def monthly_job_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Return monthly job posting counts."""
    if df.empty or "posted_date" not in df.columns:
        return pd.DataFrame(columns=["month", "count"])
    df2 = df.copy()
    df2["posted_date"] = pd.to_datetime(df2["posted_date"], errors="coerce")
    df2 = df2.dropna(subset=["posted_date"])
    df2["month"] = df2["posted_date"].dt.to_period("M").astype(str)
    return df2.groupby("month").size().reset_index(name="count").sort_values("month")


def industry_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return df.groupby("industry").size().reset_index(name="count").sort_values("count", ascending=False)


def location_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    loc_col = "location_norm" if "location_norm" in df.columns else "location"
    return df.groupby(loc_col).size().reset_index(name="count").sort_values("count", ascending=False)


def salary_distribution(df: pd.DataFrame) -> pd.Series:
    sal = df["salary_avg"].dropna()
    sal = sal[sal > 0]
    return sal


def experience_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return df.groupby("experience_level").size().reset_index(name="count").sort_values("count", ascending=False)


def work_mode_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return df.groupby("work_mode").size().reset_index(name="count").sort_values("count", ascending=False)


def company_posting_counts(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    return df.groupby("company_name").size().reset_index(name="count").sort_values("count", ascending=False).head(n)


def role_skill_heatmap_data(df: pd.DataFrame, top_roles: int = 10, top_skills: int = 12) -> pd.DataFrame:
    """
    Build a role × skill heatmap DataFrame.
    Values = count of jobs in that role requiring the skill.
    """
    from collections import Counter, defaultdict
    if df.empty:
        return pd.DataFrame()

    # Top roles
    top_role_list = df["job_title"].value_counts().head(top_roles).index.tolist()

    # Top skills
    all_skills = []
    for _, row in df.iterrows():
        skills_str = str(row.get("required_skills", "") or "")
        all_skills.extend(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())
    top_skill_list = [s for s, _ in Counter(all_skills).most_common(top_skills)]

    matrix = defaultdict(lambda: defaultdict(int))
    for _, row in df.iterrows():
        role = row["job_title"]
        if role not in top_role_list:
            continue
        skills_str = str(row.get("required_skills", "") or "")
        job_skills = set(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())
        for skill in job_skills:
            if skill in top_skill_list:
                matrix[role][skill] += 1

    return pd.DataFrame(matrix).reindex(columns=top_role_list).fillna(0)


# ─── Salary Analytics ─────────────────────────────────────────────────────────

def salary_by_role(df: pd.DataFrame) -> pd.DataFrame:
    sal = df[df["salary_avg"].notna() & (df["salary_avg"] > 0)]
    if sal.empty:
        return pd.DataFrame()
    return (sal.groupby("job_title")["salary_avg"]
            .agg(["mean", "median", "min", "max", "count"])
            .rename(columns={"mean": "avg", "count": "postings"})
            .round(0)
            .reset_index()
            .sort_values("avg", ascending=False))


def salary_by_location(df: pd.DataFrame) -> pd.DataFrame:
    loc_col = "location_norm" if "location_norm" in df.columns else "location"
    sal = df[df["salary_avg"].notna() & (df["salary_avg"] > 0)]
    if sal.empty:
        return pd.DataFrame()
    return (sal.groupby(loc_col)["salary_avg"]
            .agg(["mean", "median", "count"])
            .rename(columns={"mean": "avg", "count": "postings"})
            .round(0)
            .reset_index()
            .sort_values("avg", ascending=False))


def salary_by_experience(df: pd.DataFrame) -> pd.DataFrame:
    sal = df[df["salary_avg"].notna() & (df["salary_avg"] > 0)]
    if sal.empty:
        return pd.DataFrame()
    return (sal.groupby("experience_level")["salary_avg"]
            .agg(["mean", "median", "count"])
            .rename(columns={"mean": "avg", "count": "postings"})
            .round(0)
            .reset_index())


# ─── Comparison Analytics ─────────────────────────────────────────────────────

def compare_roles(df: pd.DataFrame, roles: list) -> dict:
    """Compare multiple job roles across various dimensions."""
    result = {}
    for role in roles:
        rdf = df[df["job_title"].str.lower() == role.lower()]
        if rdf.empty:
            rdf = df[df["job_title"].str.lower().str.contains(role.lower(), na=False)]

        # Skills
        from collections import Counter
        all_skills = []
        for _, row in rdf.iterrows():
            skills_str = str(row.get("required_skills", "") or "")
            all_skills.extend(s.strip() for s in skills_str.replace(";", ",").split(",") if s.strip())
        skill_counts = Counter(all_skills)

        sal_df = rdf[rdf["salary_avg"].notna() & (rdf["salary_avg"] > 0)]
        result[role] = {
            "posting_count": len(rdf),
            "top_skills": [s for s, _ in skill_counts.most_common(10)],
            "avg_salary": round(sal_df["salary_avg"].mean(), 0) if not sal_df.empty else None,
            "median_salary": round(sal_df["salary_avg"].median(), 0) if not sal_df.empty else None,
            "salary_min": round(sal_df["salary_avg"].min(), 0) if not sal_df.empty else None,
            "salary_max": round(sal_df["salary_avg"].max(), 0) if not sal_df.empty else None,
            "experience_dist": rdf["experience_level"].value_counts().to_dict(),
            "location_dist": rdf["location_norm"].value_counts().head(5).to_dict() if "location_norm" in rdf.columns else {},
            "all_skills": skill_counts
        }
    return result


def get_filter_options(df: pd.DataFrame) -> dict:
    """Return unique values for all filter dropdowns."""
    loc_col = "location_norm" if "location_norm" in df.columns else "location"
    return {
        "locations": sorted(df[loc_col].dropna().unique().tolist()),
        "industries": sorted(df["industry"].dropna().unique().tolist()),
        "job_roles": sorted(df["job_title"].dropna().unique().tolist()),
        "experience_levels": sorted(df["experience_level"].dropna().unique().tolist()),
        "employment_types": sorted(df["employment_type"].dropna().unique().tolist()),
        "work_modes": sorted(df["work_mode"].dropna().unique().tolist()),
    }
