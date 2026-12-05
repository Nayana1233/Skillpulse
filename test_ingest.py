"""
test_ingest.py – Tests for dataset ingestion pipeline.
"""
import pytest
import pandas as pd
import tempfile
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingest import validate_file, load_raw_dataframe, auto_map_columns, STANDARD_COLUMNS


class TestValidateFile:
    def test_valid_csv(self, tmp_path):
        from src.ingest import validate_file
        f = tmp_path / "test.csv"
        f.write_text("job_id,job_title\n1,Dev\n")
        result = validate_file(str(f))
        assert result["valid"] is True

    def test_invalid_extension(self, tmp_path):
        from src.ingest import validate_file
        f = tmp_path / "test.json"
        f.write_text("{}")
        result = validate_file(str(f))
        assert result["valid"] is False
        assert "Unsupported" in result["message"]

    def test_nonexistent_file(self):
        from src.ingest import validate_file
        result = validate_file("/nonexistent/path/file.csv")
        assert result["valid"] is False

    def test_valid_excel(self, tmp_path):
        """Excel file with .xlsx extension should be valid."""
        f = tmp_path / "test.xlsx"
        f.write_bytes(b"PK")  # Minimal content
        # Will be valid by extension check only
        result = validate_file(str(f))
        assert result["valid"] is True


class TestLoadRawDataframe:
    def test_loads_csv(self, tmp_path):
        f = tmp_path / "test.csv"
        f.write_text("job_id,job_title,company_name\nJ001,Dev,Corp\n")
        df = load_raw_dataframe(str(f))
        assert len(df) == 1
        assert "job_id" in df.columns

    def test_strips_column_whitespace(self, tmp_path):
        f = tmp_path / "test.csv"
        f.write_text(" job_id , job_title \n1,Dev\n")
        df = load_raw_dataframe(str(f))
        assert "job_id" in df.columns


class TestAutoMapColumns:
    def test_maps_standard_columns(self):
        cols = ["job_id", "job_title", "company_name", "location", "industry"]
        mapping = auto_map_columns(cols)
        # Already standard, should map to themselves
        for c in cols:
            if c in mapping:
                assert mapping[c] == c

    def test_maps_title_variant(self):
        mapping = auto_map_columns(["Title", "Company", "City"])
        # Title should map to job_title
        assert any("job_title" in v for v in mapping.values())

    def test_maps_salary_variants(self):
        mapping = auto_map_columns(["min_salary", "max_salary"])
        vals = list(mapping.values())
        assert "salary_min" in vals or "salary_max" in vals

    def test_empty_columns(self):
        mapping = auto_map_columns([])
        assert mapping == {}


class TestIngestDataframe:
    def test_basic_ingestion(self, sample_df, tmp_path, monkeypatch):
        """Test that ingest_dataframe works with a valid DataFrame."""
        from src import database as db_mod
        db_file = tmp_path / "ingest_test.db"
        monkeypatch.setattr(db_mod, "DB_PATH", db_file)
        db_mod.init_db()

        from src.ingest import ingest_dataframe
        result = ingest_dataframe(sample_df, filename="test_ingest")
        assert result["success"] is True
        assert result["inserted_jobs"] == 3

    def test_no_duplicates_on_reingest(self, sample_df, tmp_path, monkeypatch):
        """Re-ingesting the same data should not create duplicates."""
        from src import database as db_mod
        db_file = tmp_path / "dedup_test.db"
        monkeypatch.setattr(db_mod, "DB_PATH", db_file)
        db_mod.init_db()

        from src.ingest import ingest_dataframe
        result1 = ingest_dataframe(sample_df, filename="test_dedup")
        result2 = ingest_dataframe(sample_df, filename="test_dedup")

        assert result1["inserted_jobs"] == 3
        assert result2["inserted_jobs"] == 0  # Already exists

    def test_invalid_job_id_flagged(self, tmp_path, monkeypatch):
        from src import database as db_mod
        db_file = tmp_path / "invalid_test.db"
        monkeypatch.setattr(db_mod, "DB_PATH", db_file)
        db_mod.init_db()

        df = pd.DataFrame([{
            "job_id": None,
            "job_title": "Dev",
            "company_name": "Corp",
            "location": "City",
            "industry": "IT",
            "job_description": "desc",
            "required_skills": "Python",
            "experience_level": "Entry",
            "salary_min": None, "salary_max": None,
            "currency": "INR", "salary_period": "annual",
            "employment_type": "Full-time", "work_mode": "Remote",
            "education_requirements": "", "posted_date": "2024-01-01",
            "source": "", "job_application_url": ""
        }])

        from src.ingest import ingest_dataframe
        result = ingest_dataframe(df, filename="invalid")
        # Job with None job_id should not be inserted
        assert result["inserted_jobs"] == 0
