"""
database.py – SQLite database initialization and operations using parameterized SQL.
"""
import sqlite3
import os
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

DB_PATH = Path(__file__).parent.parent / "data" / "skillpulse.db"


def get_connection():
    """Return a new SQLite connection with row_factory."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def init_db():
    """Create all tables if they do not exist."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS companies (
            company_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL,
            normalized   TEXT    NOT NULL UNIQUE,
            created_at   TEXT    DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_companies_normalized ON companies(normalized);

        CREATE TABLE IF NOT EXISTS skills (
            skill_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL UNIQUE,
            category     TEXT    NOT NULL DEFAULT 'technical',
            created_at   TEXT    DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_skills_name ON skills(name);

        CREATE TABLE IF NOT EXISTS jobs (
            job_id            TEXT    PRIMARY KEY,
            job_title         TEXT,
            job_title_norm    TEXT,
            company_id        INTEGER REFERENCES companies(company_id),
            location          TEXT,
            location_norm     TEXT,
            industry          TEXT,
            job_description   TEXT,
            experience_level  TEXT,
            salary_min        REAL,
            salary_max        REAL,
            salary_avg        REAL,
            currency          TEXT,
            salary_period     TEXT,
            employment_type   TEXT,
            work_mode         TEXT,
            education_req     TEXT,
            posted_date       TEXT,
            source            TEXT,
            application_url   TEXT,
            is_valid          INTEGER DEFAULT 1,
            ingestion_run_id  INTEGER,
            created_at        TEXT    DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_jobs_title_norm   ON jobs(job_title_norm);
        CREATE INDEX IF NOT EXISTS idx_jobs_location_norm ON jobs(location_norm);
        CREATE INDEX IF NOT EXISTS idx_jobs_industry     ON jobs(industry);
        CREATE INDEX IF NOT EXISTS idx_jobs_posted_date  ON jobs(posted_date);
        CREATE INDEX IF NOT EXISTS idx_jobs_exp_level    ON jobs(experience_level);

        CREATE TABLE IF NOT EXISTS job_skills (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id    TEXT    NOT NULL REFERENCES jobs(job_id) ON DELETE CASCADE,
            skill_id  INTEGER NOT NULL REFERENCES skills(skill_id),
            UNIQUE(job_id, skill_id)
        );
        CREATE INDEX IF NOT EXISTS idx_job_skills_job   ON job_skills(job_id);
        CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills(skill_id);

        CREATE TABLE IF NOT EXISTS career_roles (
            role_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name   TEXT    NOT NULL UNIQUE,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS role_skills (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            role_id  INTEGER NOT NULL REFERENCES career_roles(role_id),
            skill_id INTEGER NOT NULL REFERENCES skills(skill_id),
            priority TEXT    DEFAULT 'medium',
            UNIQUE(role_id, skill_id)
        );

        CREATE TABLE IF NOT EXISTS ingestion_runs (
            run_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            filename     TEXT,
            total_rows   INTEGER,
            valid_rows   INTEGER,
            duplicate_rows INTEGER,
            invalid_rows   INTEGER,
            status       TEXT,
            started_at   TEXT,
            finished_at  TEXT,
            notes        TEXT
        );

        CREATE TABLE IF NOT EXISTS learning_resources (
            resource_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name    TEXT    NOT NULL,
            level        TEXT    NOT NULL,
            topic        TEXT    NOT NULL,
            resource_url TEXT,
            resource_type TEXT,
            duration_weeks INTEGER
        );
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialized at %s", DB_PATH)


def execute_query(sql: str, params=(), fetch: str = "all"):
    """
    Execute a parameterized SELECT query and return results.
    fetch: 'all', 'one', or 'none'
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if fetch == "all":
            rows = cur.fetchall()
            return [dict(r) for r in rows]
        elif fetch == "one":
            row = cur.fetchone()
            return dict(row) if row else None
        else:
            return None
    finally:
        conn.close()


def execute_write(sql: str, params=(), many=False):
    """Execute a parameterized INSERT/UPDATE/DELETE."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        if many:
            cur.executemany(sql, params)
        else:
            cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def get_db_stats():
    """Return high-level database statistics."""
    stats = {}
    conn = get_connection()
    cur = conn.cursor()
    for table in ["jobs", "companies", "skills", "job_skills", "ingestion_runs"]:
        cur.execute(f"SELECT COUNT(*) as cnt FROM {table}")  # table names are literals
        row = cur.fetchone()
        stats[table] = row["cnt"] if row else 0
    conn.close()
    return stats


def get_or_create_company(name: str, normalized: str) -> int:
    """Return existing company_id or insert a new one."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT company_id FROM companies WHERE normalized = ?", (normalized,))
    row = cur.fetchone()
    if row:
        conn.close()
        return row["company_id"]
    cur.execute(
        "INSERT INTO companies (name, normalized) VALUES (?, ?)", (name, normalized)
    )
    conn.commit()
    cid = cur.lastrowid
    conn.close()
    return cid


def get_or_create_skill(name: str, category: str = "technical") -> int:
    """Return existing skill_id or insert a new one."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT skill_id FROM skills WHERE name = ?", (name,))
    row = cur.fetchone()
    if row:
        conn.close()
        return row["skill_id"]
    cur.execute(
        "INSERT OR IGNORE INTO skills (name, category) VALUES (?, ?)", (name, category)
    )
    conn.commit()
    cur.execute("SELECT skill_id FROM skills WHERE name = ?", (name,))
    row = cur.fetchone()
    cid = row["skill_id"]
    conn.close()
    return cid


def bulk_upsert_jobs(jobs_data: list) -> int:
    """Bulk insert jobs; skip duplicates. Returns inserted count."""
    if not jobs_data:
        return 0
    conn = get_connection()
    cur = conn.cursor()
    inserted = 0
    for job in jobs_data:
        cur.execute("SELECT job_id FROM jobs WHERE job_id = ?", (job["job_id"],))
        if cur.fetchone():
            continue
        cur.execute("""
            INSERT INTO jobs (
                job_id, job_title, job_title_norm, company_id, location,
                location_norm, industry, job_description, experience_level,
                salary_min, salary_max, salary_avg, currency, salary_period,
                employment_type, work_mode, education_req, posted_date,
                source, application_url, is_valid, ingestion_run_id
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            job.get("job_id"), job.get("job_title"), job.get("job_title_norm"),
            job.get("company_id"), job.get("location"), job.get("location_norm"),
            job.get("industry"), job.get("job_description"), job.get("experience_level"),
            job.get("salary_min"), job.get("salary_max"), job.get("salary_avg"),
            job.get("currency"), job.get("salary_period"), job.get("employment_type"),
            job.get("work_mode"), job.get("education_req"), job.get("posted_date"),
            job.get("source"), job.get("application_url"), job.get("is_valid", 1),
            job.get("ingestion_run_id")
        ))
        inserted += 1
    conn.commit()
    conn.close()
    return inserted


def upsert_job_skills(job_id: str, skill_ids: list):
    """Insert job-skill associations; ignore duplicates."""
    if not skill_ids:
        return
    conn = get_connection()
    cur = conn.cursor()
    for sid in skill_ids:
        cur.execute(
            "INSERT OR IGNORE INTO job_skills (job_id, skill_id) VALUES (?, ?)",
            (job_id, sid)
        )
    conn.commit()
    conn.close()


def log_ingestion_run(filename, total, valid, dupes, invalid, status, started, notes="") -> int:
    """Record an ingestion run and return its run_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO ingestion_runs
            (filename, total_rows, valid_rows, duplicate_rows, invalid_rows,
             status, started_at, finished_at, notes)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (filename, total, valid, dupes, invalid, status, started,
          datetime.now().isoformat(), notes))
    conn.commit()
    run_id = cur.lastrowid
    conn.close()
    return run_id
