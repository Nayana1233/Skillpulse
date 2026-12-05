"""
test_data_cleaning.py – Tests for data cleaning module.
"""
import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_cleaning import (
    normalize_text, normalize_job_title, normalize_location,
    normalize_company, validate_salary, parse_date, clean_dataset,
    generate_quality_report
)


class TestNormalizeFunctions:
    def test_normalize_text_strips(self):
        assert normalize_text("  Hello World  ") == "Hello World"

    def test_normalize_text_collapses_whitespace(self):
        assert normalize_text("Hello   World") == "Hello World"

    def test_normalize_text_nan(self):
        assert normalize_text(float("nan")) == ""

    def test_normalize_text_none(self):
        assert normalize_text(None) == ""

    def test_normalize_location_bengaluru(self):
        assert normalize_location("bangalore") == "Bengaluru"
        assert normalize_location("Bangalore") == "Bengaluru"
        assert normalize_location("bengaluru") == "Bengaluru"

    def test_normalize_location_mumbai(self):
        assert normalize_location("bombay") == "Mumbai"

    def test_normalize_location_unknown(self):
        result = normalize_location("Ahmedabad")
        assert result == "Ahmedabad"

    def test_normalize_company_removes_pvt(self):
        result = normalize_company("Tech Corp Pvt. Ltd.")
        assert "Pvt" not in result
        assert "Ltd" not in result

    def test_normalize_job_title(self):
        result = normalize_job_title("sr. Data Scientist")
        assert "Senior" in result

    def test_parse_date_iso(self):
        assert parse_date("2024-06-15") == "2024-06-15"

    def test_parse_date_dd_mm_yyyy(self):
        assert parse_date("15/06/2024") == "2024-06-15"

    def test_parse_date_invalid(self):
        assert parse_date("not-a-date") is None

    def test_parse_date_none(self):
        assert parse_date(None) is None


class TestValidateSalary:
    def test_valid_salary_pair(self):
        row = {"salary_min": 500000, "salary_max": 1000000}
        s_min, s_max, valid = validate_salary(row)
        assert s_min == 500000.0
        assert s_max == 1000000.0
        assert valid is True

    def test_swapped_salary(self):
        row = {"salary_min": 1000000, "salary_max": 500000}
        s_min, s_max, valid = validate_salary(row)
        assert s_min == 500000.0
        assert s_max == 1000000.0

    def test_missing_salary(self):
        row = {"salary_min": None, "salary_max": None}
        s_min, s_max, valid = validate_salary(row)
        assert s_min is None
        assert s_max is None

    def test_zero_salary_filtered(self):
        row = {"salary_min": 0, "salary_max": 0}
        s_min, s_max, _ = validate_salary(row)
        assert s_min is None
        assert s_max is None


class TestCleanDataset:
    def test_clean_basic(self, sample_df):
        result = clean_dataset(sample_df)
        assert result["cleaned_df"] is not None
        assert len(result["cleaned_df"]) <= len(sample_df)
        assert result["original_count"] == len(sample_df)

    def test_duplicate_removal(self):
        df = pd.DataFrame([
            {"job_id": "DUPE-001", "job_title": "Data Scientist",
             "company_name": "Co", "location": "Delhi", "posted_date": "2024-01-01"},
            {"job_id": "DUPE-001", "job_title": "Data Scientist",
             "company_name": "Co", "location": "Delhi", "posted_date": "2024-01-01"},
        ])
        result = clean_dataset(df)
        assert result["stats"]["duplicates_removed"] >= 1

    def test_no_salary_replacement_with_zero(self, sample_df):
        """Missing salaries must NOT be replaced with 0."""
        result = clean_dataset(sample_df)
        df_clean = result["cleaned_df"]
        # Row 3 has no salary
        row3 = df_clean[df_clean["job_id"] == "TEST-003"]
        if not row3.empty:
            assert row3["salary_min"].isna().all() or row3["salary_min"].iloc[0] is None

    def test_date_standardization(self):
        df = pd.DataFrame([{
            "job_id": "DATE-001", "job_title": "Dev",
            "company_name": "Co", "location": "City",
            "posted_date": "15/06/2024"
        }])
        result = clean_dataset(df)
        df_clean = result["cleaned_df"]
        # Date should be standardized
        assert df_clean["posted_date"].iloc[0] == "2024-06-15"

    def test_location_normalization_in_clean(self):
        df = pd.DataFrame([{
            "job_id": "LOC-001", "job_title": "Dev",
            "company_name": "Co", "location": "bangalore",
            "posted_date": "2024-01-01"
        }])
        result = clean_dataset(df)
        df_clean = result["cleaned_df"]
        assert df_clean["location_norm"].iloc[0] == "Bengaluru"

    def test_quality_report(self, sample_df):
        result = clean_dataset(sample_df)
        report = generate_quality_report(sample_df, result["cleaned_df"])
        assert "before" in report
        assert "after" in report
        assert report["before"]["total_rows"] == len(sample_df)
