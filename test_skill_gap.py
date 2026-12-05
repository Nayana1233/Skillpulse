"""
test_skill_gap.py – Tests for skill gap analyzer.
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skill_gap import analyze_skill_gap, get_role_requirements


class TestAnalyzeSkillGap:
    def test_success_basic(self, sample_df):
        result = analyze_skill_gap(
            user_skills=["Python"],
            target_role="Data Scientist",
            df=sample_df
        )
        assert result["success"] is True

    def test_coverage_score_in_range(self, sample_df):
        result = analyze_skill_gap(["Python", "SQL"], "Data Scientist", sample_df)
        assert 0 <= result["coverage_score"] <= 100

    def test_matched_skills_included(self, sample_df):
        result = analyze_skill_gap(["Python"], "Data Scientist", sample_df)
        matched = [s["skill"] for s in result["matched_skills"]]
        assert "Python" in matched

    def test_missing_skills_identified(self, sample_df):
        result = analyze_skill_gap(["Python"], "Data Scientist", sample_df)
        # SQL should be missing
        missing = [s["skill"] for s in result["missing_skills"]]
        assert "SQL" in missing

    def test_no_matching_role(self, sample_df):
        result = analyze_skill_gap(
            ["Python"],
            "NonexistentRole12345",
            sample_df
        )
        assert result["success"] is False

    def test_empty_dataframe(self):
        result = analyze_skill_gap(["Python"], "Data Scientist", pd.DataFrame())
        assert result["success"] is False

    def test_priority_assignment(self, sample_df):
        result = analyze_skill_gap([], "Data Scientist", sample_df)
        # All skills are missing
        for item in result["missing_skills"]:
            assert item["priority"] in ("high", "medium", "low")

    def test_full_match(self, sample_df):
        result = analyze_skill_gap(
            ["Python", "Machine Learning", "SQL", "Deep Learning"],
            "Data Scientist", sample_df
        )
        # Should have 100% coverage
        assert result["coverage_score"] == 100.0


class TestGetRoleRequirements:
    def test_returns_dict(self, sample_df):
        result = get_role_requirements("Data Scientist", sample_df)
        assert isinstance(result, dict)
        assert "skills" in result
        assert "total" in result

    def test_no_role_match(self, sample_df):
        result = get_role_requirements("ZZZ_NonExistent", sample_df)
        assert result["total"] == 0
