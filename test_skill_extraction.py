"""
test_skill_extraction.py – Tests for skill extraction module.
"""
import pytest
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skill_extraction import (
    normalize_skill, extract_skills_from_text, extract_skills_from_csv_field,
    extract_skills_from_job, get_skill_category, compute_skill_demand,
    compute_monthly_skill_trends, identify_emerging_skills
)


class TestNormalizeSkill:
    def test_alias_python(self):
        assert normalize_skill("py") == "Python"

    def test_alias_sklearn(self):
        assert normalize_skill("sklearn") == "Scikit-learn"

    def test_alias_powerbi(self):
        assert normalize_skill("powerbi") == "Power BI"

    def test_already_canonical(self):
        assert normalize_skill("Python") == "Python"

    def test_case_insensitive(self):
        result = normalize_skill("machine learning")
        assert result == "Machine Learning"


class TestExtractSkillsFromText:
    def test_python_found(self):
        skills = extract_skills_from_text("Must know Python and SQL")
        assert "Python" in skills

    def test_sql_found(self):
        skills = extract_skills_from_text("Strong SQL and Excel skills required")
        assert "SQL" in skills

    def test_soft_skill_found(self):
        skills = extract_skills_from_text("Must have strong Communication skills")
        assert "Communication" in skills

    def test_empty_text(self):
        assert extract_skills_from_text("") == []

    def test_none_text(self):
        assert extract_skills_from_text(None) == []

    def test_no_duplicates(self):
        skills = extract_skills_from_text("Python Python Python SQL")
        assert skills.count("Python") <= 1

    def test_multiple_skills(self):
        skills = extract_skills_from_text(
            "Looking for Data Scientist with Python, Machine Learning, SQL and Deep Learning"
        )
        assert len(skills) >= 3


class TestExtractSkillsFromCSVField:
    def test_semicolon_separated(self):
        skills = extract_skills_from_csv_field("Python; SQL; Machine Learning")
        assert "Python" in skills
        assert "SQL" in skills

    def test_comma_separated(self):
        skills = extract_skills_from_csv_field("Python, SQL, AWS")
        assert "Python" in skills

    def test_empty_field(self):
        assert extract_skills_from_csv_field("") == []

    def test_none_field(self):
        assert extract_skills_from_csv_field(None) == []

    def test_no_duplicates(self):
        skills = extract_skills_from_csv_field("Python; Python; SQL")
        # Should only have Python once
        assert len([s for s in skills if s == "Python"]) == 1


class TestGetSkillCategory:
    def test_python_is_technical(self):
        assert get_skill_category("Python") == "technical"

    def test_communication_is_soft(self):
        assert get_skill_category("Communication") == "soft"

    def test_teamwork_is_soft(self):
        assert get_skill_category("Teamwork") == "soft"

    def test_aws_is_technical(self):
        assert get_skill_category("AWS") == "technical"


class TestComputeSkillDemand:
    def test_returns_dataframe(self, sample_df):
        result = compute_skill_demand(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_required_columns(self, sample_df):
        result = compute_skill_demand(sample_df)
        assert "skill" in result.columns
        assert "count" in result.columns
        assert "pct_jobs" in result.columns
        assert "category" in result.columns

    def test_pct_in_range(self, sample_df):
        result = compute_skill_demand(sample_df)
        assert result["pct_jobs"].max() <= 100.0
        assert result["pct_jobs"].min() >= 0.0

    def test_sorted_by_count(self, sample_df):
        result = compute_skill_demand(sample_df)
        if len(result) > 1:
            assert result["count"].iloc[0] >= result["count"].iloc[-1]

    def test_each_skill_once_per_job(self, sample_df):
        """SQL appears in TEST-001 and TEST-003 (count=2), not 4."""
        result = compute_skill_demand(sample_df)
        sql_rows = result[result["skill"] == "SQL"]
        if not sql_rows.empty:
            assert sql_rows["count"].iloc[0] == 2

    def test_empty_dataframe(self):
        result = compute_skill_demand(pd.DataFrame())
        assert result.empty

    def test_category_values(self, sample_df):
        result = compute_skill_demand(sample_df)
        cats = result["category"].unique()
        for cat in cats:
            assert cat in ("technical", "soft")


class TestMonthlySkillTrends:
    def test_returns_dataframe(self, sample_df):
        result = compute_monthly_skill_trends(sample_df)
        # May be empty if only 2 months
        assert isinstance(result, pd.DataFrame)

    def test_no_data_returns_empty(self):
        df = pd.DataFrame(columns=["job_id", "job_title", "required_skills"])
        result = compute_monthly_skill_trends(df)
        assert result.empty
