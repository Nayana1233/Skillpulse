"""
data_cleaning.py – Automated cleaning, normalization and validation of job market data.
"""
import re
import pandas as pd
import numpy as np
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

TITLE_NORMALIZATIONS = {
    "sr.": "Senior", "sr ": "Senior ", "jr.": "Junior", "jr ": "Junior ",
    "eng.": "Engineer", "dev ": "Developer ", "mgr ": "Manager ",
    "ml ": "Machine Learning ", "ai ": "AI ", "sde ": "Software Developer ",
    "swe ": "Software Engineer ", "qa ": "Quality Assurance "
}

LOCATION_NORMALIZATIONS = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "delhi": "Delhi", "new delhi": "Delhi", "ncr": "Delhi",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
    "chennai": "Chennai", "madras": "Chennai",
    "kolkata": "Kolkata", "calcutta": "Kolkata",
    "pune": "Pune",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "noida": "Noida",
    "ahmedabad": "Ahmedabad",
    "mysuru": "Mysuru", "mysore": "Mysuru",
    "remote": "Remote",
    "work from home": "Remote", "wfh": "Remote",
    "pan india": "Pan India",
}

EMPLOYMENT_TYPES = {"full-time", "part-time", "contract", "internship", "freelance"}
WORK_MODES = {"remote", "onsite", "hybrid"}
EXPERIENCE_LEVELS = {"entry", "mid", "senior", "lead", "executive"}


def normalize_text(text: str) -> str:
    if pd.isna(text) or not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text.strip())


def normalize_job_title(title: str) -> str:
    if not title:
        return ""
    t = title.strip()
    for abbr, full in TITLE_NORMALIZATIONS.items():
        t = re.sub(re.escape(abbr), full, t, flags=re.IGNORECASE)
    return t.strip()


def normalize_location(loc: str) -> str:
    if pd.isna(loc) or not loc:
        return ""
    loc_lower = loc.strip().lower()
    return LOCATION_NORMALIZATIONS.get(loc_lower, loc.strip().title())


def normalize_company(name: str) -> str:
    if pd.isna(name) or not name:
        return ""
    name = re.sub(r"\b(pvt\.?|ltd\.?|llp|inc\.?|corp\.?|limited|private|public)\b", "",
                  name, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", name).strip().title()


def validate_salary(row, min_col="salary_min", max_col="salary_max"):
    """Return (min, max, is_valid) after basic validation."""
    s_min = row.get(min_col)
    s_max = row.get(max_col)

    def _safe_float(v):
        try:
            f = float(v)
            return f if f > 0 else None
        except (TypeError, ValueError):
            return None

    s_min = _safe_float(s_min)
    s_max = _safe_float(s_max)

    if s_min is not None and s_max is not None:
        if s_min > s_max:
            s_min, s_max = s_max, s_min
        return s_min, s_max, True
    return s_min, s_max, True


def parse_date(date_str):
    if pd.isna(date_str) or not date_str:
        return None
    formats = [
        "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y",
        "%Y/%m/%d", "%d %b %Y", "%B %d, %Y", "%d-%b-%Y"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(str(date_str).strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_dataset(df: pd.DataFrame, column_map: dict = None) -> dict:
    """
    Full cleaning pipeline. Returns a dict with:
        cleaned_df, original_count, cleaned_count, stats
    """
    original_count = len(df)
    stats = {
        "original_rows": original_count,
        "duplicates_removed": 0,
        "missing_titles_filled": 0,
        "salary_issues_fixed": 0,
        "invalid_rows_flagged": 0,
        "dates_standardized": 0,
    }

    # --- Apply column mapping ---
    if column_map:
        df = df.rename(columns=column_map)

    # Ensure required columns exist
    required_cols = [
        "job_id", "job_title", "company_name", "location", "industry",
        "job_description", "required_skills", "experience_level",
        "salary_min", "salary_max", "currency", "salary_period",
        "employment_type", "work_mode", "education_requirements",
        "posted_date", "source", "job_application_url"
    ]
    for col in required_cols:
        if col not in df.columns:
            df[col] = None

    # --- Remove complete duplicates ---
    before = len(df)
    df = df.drop_duplicates(subset=["job_id"], keep="first")
    df = df.drop_duplicates(
        subset=["job_title", "company_name", "location", "posted_date"],
        keep="first"
    )
    stats["duplicates_removed"] = before - len(df)

    # --- Normalize text fields ---
    df["job_title"] = df["job_title"].apply(normalize_text)
    df["job_title_norm"] = df["job_title"].apply(normalize_job_title)
    df["company_name"] = df["company_name"].apply(normalize_text)
    df["company_norm"] = df["company_name"].apply(normalize_company)
    df["location"] = df["location"].apply(normalize_text)
    df["location_norm"] = df["location"].apply(normalize_location)
    df["industry"] = df["industry"].apply(normalize_text)

    # --- Handle missing job titles ---
    missing_title_mask = df["job_title"].str.strip() == ""
    stats["missing_titles_filled"] = int(missing_title_mask.sum())
    df.loc[missing_title_mask, "is_valid"] = 0

    # --- Standardize dates ---
    date_parsed = df["posted_date"].apply(parse_date)
    stats["dates_standardized"] = int((date_parsed != df["posted_date"]).sum())
    df["posted_date"] = date_parsed

    # --- Validate & normalize salaries ---
    salary_results = df.apply(
        lambda r: validate_salary(r, "salary_min", "salary_max"), axis=1
    )
    df["salary_min"] = salary_results.apply(lambda x: x[0])
    df["salary_max"] = salary_results.apply(lambda x: x[1])

    # Compute avg salary only when both values present
    has_both = df["salary_min"].notna() & df["salary_max"].notna()
    df["salary_avg"] = None
    df.loc[has_both, "salary_avg"] = (df.loc[has_both, "salary_min"] + df.loc[has_both, "salary_max"]) / 2

    # --- Normalize categorical fields ---
    df["employment_type"] = df["employment_type"].apply(
        lambda x: normalize_text(x) if pd.notna(x) else ""
    )
    df["work_mode"] = df["work_mode"].apply(
        lambda x: normalize_text(x) if pd.notna(x) else ""
    )
    df["experience_level"] = df["experience_level"].apply(
        lambda x: normalize_text(x) if pd.notna(x) else ""
    )

    # --- Flag records missing job_id ---
    df["is_valid"] = df.get("is_valid", 1)
    invalid_mask = df["job_id"].isna() | (df["job_id"].astype(str).str.strip() == "")
    df.loc[invalid_mask, "is_valid"] = 0
    stats["invalid_rows_flagged"] = int(invalid_mask.sum())

    cleaned_count = len(df)
    stats["cleaned_rows"] = cleaned_count
    stats["removal_rate_pct"] = round(
        (original_count - cleaned_count) / max(original_count, 1) * 100, 2
    )

    return {
        "cleaned_df": df,
        "original_count": original_count,
        "cleaned_count": cleaned_count,
        "stats": stats
    }


def generate_quality_report(original_df: pd.DataFrame, cleaned_df: pd.DataFrame) -> dict:
    """Generate before/after data quality statistics."""
    report = {}

    for label, df in [("before", original_df), ("after", cleaned_df)]:
        report[label] = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "null_counts": df.isnull().sum().to_dict(),
            "null_pct": (df.isnull().mean() * 100).round(2).to_dict(),
            "duplicate_rows": int(df.duplicated().sum()),
        }
        # Salary coverage
        if "salary_min" in df.columns:
            has_salary = df["salary_min"].notna() | df["salary_max"].notna()
            report[label]["salary_coverage_pct"] = round(has_salary.mean() * 100, 2)

    return report
