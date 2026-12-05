"""
ingest.py – Dataset upload, validation, and ingestion into the database.
"""
import os
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

from src.database import (
    init_db, get_or_create_company, get_or_create_skill, bulk_upsert_jobs,
    upsert_job_skills, log_ingestion_run, get_connection
)
from src.data_cleaning import clean_dataset, generate_quality_report
from src.skill_extraction import extract_skills_from_job, get_skill_category

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
MAX_FILE_SIZE_MB = 50

STANDARD_COLUMNS = [
    "job_id", "job_title", "company_name", "location", "industry",
    "job_description", "required_skills", "experience_level",
    "salary_min", "salary_max", "currency", "salary_period",
    "employment_type", "work_mode", "education_requirements",
    "posted_date", "source", "job_application_url"
]


def validate_file(file_path: str) -> dict:
    """Validate file type and size. Returns {'valid': bool, 'message': str}."""
    path = Path(file_path)
    if not path.exists():
        return {"valid": False, "message": f"File not found: {file_path}"}
    suffix = path.suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return {"valid": False, "message": f"Unsupported file type: {suffix}"}
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        return {"valid": False, "message": f"File too large: {size_mb:.1f} MB (max {MAX_FILE_SIZE_MB} MB)"}
    return {"valid": True, "message": "File is valid"}


def load_raw_dataframe(file_path: str) -> pd.DataFrame:
    """Load CSV or Excel file into a DataFrame."""
    suffix = Path(file_path).suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(file_path, dtype=str, low_memory=False)
    else:
        df = pd.read_excel(file_path, dtype=str)
    # Strip whitespace from column names
    df.columns = [c.strip() for c in df.columns]
    return df


def auto_map_columns(df_columns: list) -> dict:
    """
    Attempt to automatically map dataset columns to standard schema columns.
    Returns a dict: {original_col: standard_col}
    """
    standard_lower = {c.lower().replace(" ", "_"): c for c in STANDARD_COLUMNS}
    mapping = {}
    for col in df_columns:
        col_clean = col.lower().strip().replace(" ", "_").replace("-", "_")
        if col_clean in standard_lower:
            mapping[col] = standard_lower[col_clean]
        # Fuzzy matches for common variants
        elif "job_id" in col_clean or "id" == col_clean:
            mapping[col] = "job_id"
        elif "title" in col_clean:
            mapping[col] = "job_title"
        elif "company" in col_clean:
            mapping[col] = "company_name"
        elif col_clean in ("city", "state", "loc"):
            mapping[col] = "location"
        elif "industry" in col_clean or "sector" in col_clean:
            mapping[col] = "industry"
        elif "description" in col_clean or "desc" in col_clean:
            mapping[col] = "job_description"
        elif "skill" in col_clean and "req" in col_clean:
            mapping[col] = "required_skills"
        elif col_clean == "skills":
            mapping[col] = "required_skills"
        elif "experience" in col_clean or "exp_level" in col_clean:
            mapping[col] = "experience_level"
        elif "min" in col_clean and "salary" in col_clean:
            mapping[col] = "salary_min"
        elif "max" in col_clean and "salary" in col_clean:
            mapping[col] = "salary_max"
        elif "currency" in col_clean:
            mapping[col] = "currency"
        elif "period" in col_clean or "pay_period" in col_clean:
            mapping[col] = "salary_period"
        elif "employment" in col_clean or "job_type" in col_clean:
            mapping[col] = "employment_type"
        elif "mode" in col_clean or "work_type" in col_clean:
            mapping[col] = "work_mode"
        elif "education" in col_clean:
            mapping[col] = "education_requirements"
        elif "date" in col_clean or "posted" in col_clean:
            mapping[col] = "posted_date"
        elif "source" in col_clean:
            mapping[col] = "source"
        elif "url" in col_clean or "link" in col_clean or "apply" in col_clean:
            mapping[col] = "job_application_url"
    return mapping


def ingest_dataframe(df: pd.DataFrame, filename: str = "uploaded",
                     save_raw: bool = True) -> dict:
    """
    Full ingestion pipeline:
    1. Clean the data
    2. Insert into database
    3. Extract and store skills
    Returns a detailed result dict.
    """
    started = datetime.now().isoformat()
    init_db()

    # Save original for quality report
    original_df = df.copy()

    # Clean
    clean_result = clean_dataset(df)
    cleaned_df = clean_result["cleaned_df"]

    # Quality report
    quality = generate_quality_report(original_df, cleaned_df)

    # Save processed copy
    processed_path = Path(__file__).parent.parent / "data" / "processed" / f"{filename}_cleaned.csv"
    cleaned_df.to_csv(processed_path, index=False)

    # Save raw copy
    if save_raw:
        raw_path = Path(__file__).parent.parent / "data" / "raw" / f"{filename}_raw.csv"
        original_df.to_csv(raw_path, index=False)

    total = len(original_df)
    duplicates = clean_result["stats"]["duplicates_removed"]
    invalid = clean_result["stats"]["invalid_rows_flagged"]
    valid_rows = len(cleaned_df[cleaned_df.get("is_valid", pd.Series([1]*len(cleaned_df))) != 0])

    # Insert into DB
    inserted_jobs = 0
    inserted_skills = 0
    errors = []

    for _, row in cleaned_df.iterrows():
        row_dict = row.to_dict()

        # Skip invalid rows
        if str(row_dict.get("is_valid", "1")) == "0":
            continue

        # Skip rows with missing/empty job_id
        raw_job_id = row_dict.get("job_id")
        if raw_job_id is None or str(raw_job_id).strip() in ("", "nan", "None"):
            continue

        # Company
        cname = str(row_dict.get("company_name", "") or "Unknown")
        cnorm = str(row_dict.get("company_norm", cname))
        try:
            company_id = get_or_create_company(cname, cnorm)
        except Exception:
            company_id = None

        # Build job record
        job_record = {
            "job_id": str(row_dict.get("job_id", "")),
            "job_title": row_dict.get("job_title"),
            "job_title_norm": row_dict.get("job_title_norm"),
            "company_id": company_id,
            "location": row_dict.get("location"),
            "location_norm": row_dict.get("location_norm"),
            "industry": row_dict.get("industry"),
            "job_description": row_dict.get("job_description"),
            "experience_level": row_dict.get("experience_level"),
            "salary_min": row_dict.get("salary_min") if not _is_nan(row_dict.get("salary_min")) else None,
            "salary_max": row_dict.get("salary_max") if not _is_nan(row_dict.get("salary_max")) else None,
            "salary_avg": row_dict.get("salary_avg") if not _is_nan(row_dict.get("salary_avg")) else None,
            "currency": row_dict.get("currency"),
            "salary_period": row_dict.get("salary_period"),
            "employment_type": row_dict.get("employment_type"),
            "work_mode": row_dict.get("work_mode"),
            "education_req": row_dict.get("education_requirements"),
            "posted_date": row_dict.get("posted_date"),
            "source": row_dict.get("source"),
            "application_url": row_dict.get("job_application_url"),
            "is_valid": 1,
            "ingestion_run_id": None
        }

        try:
            n = bulk_upsert_jobs([job_record])
            inserted_jobs += n
        except Exception as e:
            errors.append(str(e))
            continue

        # Skills
        if n > 0:
            try:
                skills = extract_skills_from_job(row_dict)
                skill_ids = []
                for skill in skills:
                    cat = get_skill_category(skill)
                    sid = get_or_create_skill(skill, cat)
                    skill_ids.append(sid)
                    inserted_skills += 1
                upsert_job_skills(job_record["job_id"], skill_ids)
            except Exception as e:
                errors.append(f"Skills for {job_record['job_id']}: {e}")

    # Log ingestion run
    run_id = log_ingestion_run(
        filename, total, inserted_jobs, duplicates, invalid,
        "success" if not errors else "partial",
        started,
        notes=f"{len(errors)} errors" if errors else ""
    )

    return {
        "success": True,
        "run_id": run_id,
        "original_rows": total,
        "inserted_jobs": inserted_jobs,
        "duplicates_removed": duplicates,
        "invalid_rows": invalid,
        "skills_inserted": inserted_skills,
        "cleaning_stats": clean_result["stats"],
        "quality_report": quality,
        "errors": errors[:10],  # limit to first 10
        "processed_path": str(processed_path)
    }


def ingest_file(file_path: str, column_map: dict = None) -> dict:
    """Convenience wrapper: validate → load → map → ingest."""
    validation = validate_file(file_path)
    if not validation["valid"]:
        return {"success": False, "message": validation["message"]}

    df = load_raw_dataframe(file_path)
    auto_map = auto_map_columns(list(df.columns))

    # Merge auto map with user-provided map (user takes precedence)
    if column_map:
        auto_map.update(column_map)

    # Rename
    df = df.rename(columns=auto_map)
    filename = Path(file_path).stem
    return ingest_dataframe(df, filename=filename)


def _is_nan(v) -> bool:
    if v is None:
        return True
    try:
        import math
        return math.isnan(float(v))
    except (TypeError, ValueError):
        return False


def get_jobs_dataframe() -> pd.DataFrame:
    """Load all jobs from DB into a Pandas DataFrame, including aggregated skills."""
    db_path = Path(__file__).parent.parent / "data" / "skillpulse.db"
    if not db_path.exists():
        return pd.DataFrame()
    import sqlite3 as _sqlite3
    conn = _sqlite3.connect(str(db_path))
    try:
        df = pd.read_sql_query("""
            SELECT j.*, c.name as company_name
            FROM jobs j
            LEFT JOIN companies c ON j.company_id = c.company_id
            WHERE j.is_valid = 1
        """, conn)
        # Attach aggregated required_skills from job_skills + skills tables
        if not df.empty:
            skills_df = pd.read_sql_query("""
                SELECT js.job_id, GROUP_CONCAT(s.name, '; ') as required_skills
                FROM job_skills js
                JOIN skills s ON js.skill_id = s.skill_id
                GROUP BY js.job_id
            """, conn)
            df = df.merge(skills_df, on="job_id", how="left")
            df["required_skills"] = df["required_skills"].fillna("")
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df
