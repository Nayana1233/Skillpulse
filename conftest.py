"""
conftest.py – Shared fixtures for SkillPulse test suite.
"""
import sys
import pytest
import pandas as pd
from pathlib import Path

# Ensure src is importable
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def sample_df():
    """Return a small sample DataFrame matching the SkillPulse schema."""
    return pd.DataFrame([
        {
            "job_id": "TEST-001",
            "job_title": "Data Scientist",
            "job_title_norm": "Data Scientist",
            "company_name": "Test Corp",
            "company_norm": "Test Corp",
            "location": "Bengaluru",
            "location_norm": "Bengaluru",
            "industry": "IT Services",
            "job_description": "Looking for a Data Scientist with Python, Machine Learning, SQL and Deep Learning skills.",
            "required_skills": "Python; Machine Learning; SQL; Deep Learning",
            "experience_level": "Mid",
            "salary_min": 1000000.0,
            "salary_max": 1500000.0,
            "salary_avg": 1250000.0,
            "currency": "INR",
            "salary_period": "annual",
            "employment_type": "Full-time",
            "work_mode": "Remote",
            "education_req": "Bachelor's degree",
            "posted_date": "2024-06-15",
            "source": "Test",
            "application_url": "",
            "is_valid": 1
        },
        {
            "job_id": "TEST-002",
            "job_title": "Cloud Engineer",
            "job_title_norm": "Cloud Engineer",
            "company_name": "Cloud Co",
            "company_norm": "Cloud Co",
            "location": "Mumbai",
            "location_norm": "Mumbai",
            "industry": "Healthcare",
            "job_description": "Cloud Engineer with AWS, Docker, Kubernetes and Linux experience.",
            "required_skills": "AWS; Docker; Kubernetes; Linux",
            "experience_level": "Senior",
            "salary_min": 1500000.0,
            "salary_max": 2500000.0,
            "salary_avg": 2000000.0,
            "currency": "INR",
            "salary_period": "annual",
            "employment_type": "Contract",
            "work_mode": "Onsite",
            "education_req": "Bachelor's degree",
            "posted_date": "2024-07-20",
            "source": "Test",
            "application_url": "",
            "is_valid": 1
        },
        {
            "job_id": "TEST-003",
            "job_title": "Data Analyst",
            "job_title_norm": "Data Analyst",
            "company_name": "Analytics Inc",
            "company_norm": "Analytics Inc",
            "location": "Delhi",
            "location_norm": "Delhi",
            "industry": "E-commerce",
            "job_description": "Data Analyst with SQL, Power BI, Excel and Communication skills.",
            "required_skills": "SQL; Power BI; Excel; Communication",
            "experience_level": "Entry",
            "salary_min": None,
            "salary_max": None,
            "salary_avg": None,
            "currency": "INR",
            "salary_period": "annual",
            "employment_type": "Full-time",
            "work_mode": "Hybrid",
            "education_req": "Bachelor's degree",
            "posted_date": "2024-08-10",
            "source": "Test",
            "application_url": "https://example.com/apply",
            "is_valid": 1
        },
    ])


@pytest.fixture
def db_path(tmp_path):
    """Return a temporary database path."""
    return str(tmp_path / "test_skillpulse.db")
