"""
automation.py – Automated workflows for data refresh, validation and scheduled tasks.
"""
import os
import logging
import shutil
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
BACKUP_DIR = DATA_DIR / "backup"


def refresh_data(source_path: str = None) -> dict:
    """
    Full automated data refresh pipeline:
    1. Validate source file
    2. Backup existing processed data
    3. Re-ingest
    4. Recalculate analytics
    Returns detailed result dict.
    """
    started = datetime.now().isoformat()
    result = {"success": False, "steps": [], "started": started}

    # Step 1: Find source file
    if not source_path:
        # Look for any CSV in data/raw
        raw_files = list(RAW_DIR.glob("*.csv"))
        if not raw_files:
            # Try the demo dataset
            demo_files = list((DATA_DIR / "demo").glob("*.csv"))
            if demo_files:
                source_path = str(demo_files[0])
            else:
                result["steps"].append({"step": "find_source", "status": "failed", "message": "No source file found."})
                return result
        else:
            source_path = str(sorted(raw_files, key=os.path.getmtime)[-1])  # most recent

    result["steps"].append({"step": "find_source", "status": "ok", "message": f"Found: {source_path}"})

    # Step 2: Validate
    from src.ingest import validate_file
    validation = validate_file(source_path)
    if not validation["valid"]:
        result["steps"].append({"step": "validate", "status": "failed", "message": validation["message"]})
        return result
    result["steps"].append({"step": "validate", "status": "ok", "message": "File validation passed."})

    # Step 3: Backup existing processed data
    _backup_processed_data()
    result["steps"].append({"step": "backup", "status": "ok", "message": "Existing data backed up."})

    # Step 4: Ingest
    try:
        from src.ingest import ingest_file
        ingest_result = ingest_file(source_path)
        if ingest_result.get("success"):
            result["steps"].append({
                "step": "ingest",
                "status": "ok",
                "message": f"Ingested {ingest_result['inserted_jobs']} jobs, {ingest_result['skills_inserted']} skill records."
            })
        else:
            result["steps"].append({"step": "ingest", "status": "failed", "message": ingest_result.get("message", "Unknown error")})
            _restore_backup()
            return result
    except Exception as e:
        result["steps"].append({"step": "ingest", "status": "failed", "message": str(e)})
        _restore_backup()
        return result

    result["success"] = True
    result["finished"] = datetime.now().isoformat()
    result["ingest_result"] = ingest_result
    _write_refresh_log(result)
    logger.info("Data refresh completed successfully.")
    return result


def _backup_processed_data():
    """Copy processed data to backup directory."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for f in PROCESSED_DIR.glob("*.csv"):
        shutil.copy2(f, BACKUP_DIR / f"{f.stem}_{timestamp}{f.suffix}")


def _restore_backup():
    """Restore most recent backup if refresh fails."""
    backup_files = sorted(BACKUP_DIR.glob("*.csv"), key=os.path.getmtime)
    if not backup_files:
        logger.warning("No backup found to restore.")
        return
    for f in backup_files[-5:]:
        shutil.copy2(f, PROCESSED_DIR / f.name)
    logger.info("Backup restored.")


def _write_refresh_log(result: dict):
    """Append a log entry to the refresh log file."""
    log_path = DATA_DIR / "refresh_log.txt"
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{result['started']}] Status: {'SUCCESS' if result['success'] else 'FAILED'}\n")
        for step in result["steps"]:
            f.write(f"  {step['step']}: {step['status']} – {step['message']}\n")
        f.write("\n")


def run_data_validation(df=None) -> dict:
    """Validate the current dataset and return a quality report."""
    if df is None:
        from src.ingest import get_jobs_dataframe
        df = get_jobs_dataframe()
    if df.empty:
        return {"valid": False, "message": "No data loaded."}

    issues = []
    if df["job_title"].isna().sum() > 0:
        issues.append(f"Missing job titles: {df['job_title'].isna().sum()}")
    if df["company_name"].isna().sum() > df["company_name"].count() * 0.5:
        issues.append("More than 50% of records have missing company names.")
    if "salary_avg" in df.columns:
        sal_coverage = df["salary_avg"].notna().mean() * 100
    else:
        sal_coverage = 0

    return {
        "valid": len(issues) == 0,
        "total_records": len(df),
        "issues": issues,
        "salary_coverage_pct": round(sal_coverage, 1),
        "checked_at": datetime.now().isoformat()
    }


def generate_automation_report() -> dict:
    """Return summary of last ingestion runs."""
    from src.database import execute_query
    runs = execute_query("""
        SELECT run_id, filename, total_rows, valid_rows, duplicate_rows,
               invalid_rows, status, started_at, finished_at
        FROM ingestion_runs
        ORDER BY run_id DESC
        LIMIT 10
    """)
    return {"ingestion_runs": runs, "count": len(runs)}
