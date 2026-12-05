"""
test_database.py – Tests for database operations.
"""
import pytest
import sys
import os
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def temp_db(monkeypatch, tmp_path):
    """Patch DB_PATH to use a temp db for each test."""
    db_file = tmp_path / "test.db"
    import src.database as db_module
    monkeypatch.setattr(db_module, "DB_PATH", db_file)
    db_module.init_db()
    return db_file


class TestInitDB:
    def test_creates_database(self, temp_db):
        assert temp_db.exists()

    def test_idempotent(self, temp_db):
        """Calling init_db twice should not raise."""
        from src.database import init_db
        init_db()  # Second call
        assert temp_db.exists()


class TestGetOrCreateCompany:
    def test_creates_new_company(self, temp_db):
        from src.database import get_or_create_company
        cid = get_or_create_company("Test Corp", "test corp")
        assert isinstance(cid, int)
        assert cid > 0

    def test_returns_existing_company(self, temp_db):
        from src.database import get_or_create_company
        cid1 = get_or_create_company("Test Corp", "test corp")
        cid2 = get_or_create_company("Test Corp", "test corp")
        assert cid1 == cid2


class TestGetOrCreateSkill:
    def test_creates_new_skill(self, temp_db):
        from src.database import get_or_create_skill
        sid = get_or_create_skill("Python", "technical")
        assert isinstance(sid, int)
        assert sid > 0

    def test_returns_existing_skill(self, temp_db):
        from src.database import get_or_create_skill
        sid1 = get_or_create_skill("Python", "technical")
        sid2 = get_or_create_skill("Python", "technical")
        assert sid1 == sid2


class TestBulkUpsertJobs:
    def test_inserts_job(self, temp_db):
        from src.database import bulk_upsert_jobs, get_or_create_company
        cid = get_or_create_company("Corp", "corp")
        job = {
            "job_id": "DB-TEST-001",
            "job_title": "Data Scientist",
            "job_title_norm": "Data Scientist",
            "company_id": cid,
            "location": "Bengaluru",
            "location_norm": "Bengaluru",
            "industry": "IT",
            "job_description": "Test",
            "experience_level": "Mid",
            "salary_min": 1000000.0,
            "salary_max": 1500000.0,
            "salary_avg": 1250000.0,
            "currency": "INR",
            "salary_period": "annual",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "education_req": "B.Tech",
            "posted_date": "2024-06-01",
            "source": "Test",
            "application_url": "",
            "is_valid": 1,
            "ingestion_run_id": None
        }
        inserted = bulk_upsert_jobs([job])
        assert inserted == 1

    def test_no_duplicate_insert(self, temp_db):
        from src.database import bulk_upsert_jobs, get_or_create_company
        cid = get_or_create_company("Corp2", "corp2")
        job = {
            "job_id": "DB-TEST-DUP",
            "job_title": "Dev",
            "job_title_norm": "Dev",
            "company_id": cid,
            "location": "Mumbai",
            "location_norm": "Mumbai",
            "industry": "IT",
            "job_description": "",
            "experience_level": "Entry",
            "salary_min": None, "salary_max": None, "salary_avg": None,
            "currency": "INR", "salary_period": "annual",
            "employment_type": "Full-time", "work_mode": "Remote",
            "education_req": "", "posted_date": "2024-01-01",
            "source": "", "application_url": "", "is_valid": 1,
            "ingestion_run_id": None
        }
        bulk_upsert_jobs([job])
        # Insert again
        inserted = bulk_upsert_jobs([job])
        assert inserted == 0


class TestGetDBStats:
    def test_returns_dict(self, temp_db):
        from src.database import get_db_stats
        stats = get_db_stats()
        assert isinstance(stats, dict)
        assert "jobs" in stats

    def test_initial_zero_counts(self, temp_db):
        from src.database import get_db_stats
        stats = get_db_stats()
        assert stats["jobs"] == 0


class TestLogIngestionRun:
    def test_creates_run(self, temp_db):
        from src.database import log_ingestion_run
        run_id = log_ingestion_run("test.csv", 100, 95, 5, 0, "success", "2024-01-01T00:00:00")
        assert run_id > 0
