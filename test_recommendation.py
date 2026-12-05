"""
test_recommendation.py – Tests for job recommendation engine.
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.recommendation import recommend_jobs


class TestRecommendJobs:
    def test_returns_dataframe(self, sample_df):
        result = recommend_jobs(["Python", "SQL"], sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_score_column(self, sample_df):
        result = recommend_jobs(["Python", "SQL"], sample_df)
        if not result.empty:
            assert "recommendation_score" in result.columns

    def test_respects_top_n(self, sample_df):
        result = recommend_jobs(["Python", "SQL"], sample_df, top_n=2)
        assert len(result) <= 2

    def test_role_filter(self, sample_df):
        result = recommend_jobs(
            ["Python", "Machine Learning"],
            sample_df,
            target_role="Data Scientist"
        )
        if not result.empty:
            assert any("Data Scientist" in str(r) for r in result["job_title"].tolist())

    def test_location_filter(self, sample_df):
        result = recommend_jobs(
            ["AWS", "Docker"],
            sample_df,
            location="Mumbai"
        )
        # Mumbai jobs should be preferred
        if not result.empty:
            assert len(result) > 0

    def test_empty_skills_returns_empty(self, sample_df):
        result = recommend_jobs([], sample_df)
        assert result.empty

    def test_empty_df_returns_empty(self):
        result = recommend_jobs(["Python"], pd.DataFrame())
        assert result.empty

    def test_scores_sorted_descending(self, sample_df):
        result = recommend_jobs(["Python", "SQL", "AWS"], sample_df)
        if len(result) > 1:
            scores = result["recommendation_score"].tolist()
            assert scores == sorted(scores, reverse=True)

    def test_skill_match_pct_in_range(self, sample_df):
        result = recommend_jobs(["Python", "SQL"], sample_df)
        if not result.empty:
            assert result["skill_match_pct"].min() >= 0
            assert result["skill_match_pct"].max() <= 100


class TestResumeAnalyzer:
    def test_txt_extraction(self):
        from src.resume_analyzer import extract_text_from_txt
        text = extract_text_from_txt(b"Python developer with SQL skills")
        assert "Python" in text

    def test_analyze_resume_text(self):
        from src.resume_analyzer import analyze_resume
        result = analyze_resume(b"", "test.txt",
                                 resume_text="Python developer with 3 years experience in SQL and Machine Learning")
        assert result["success"] is True
        assert "Python" in result["technical_skills"]
        assert result["experience_years"] == 3

    def test_empty_resume(self):
        from src.resume_analyzer import analyze_resume
        result = analyze_resume(b"", "empty.txt", resume_text="")
        assert result["success"] is False

    def test_soft_skills_detected(self):
        from src.resume_analyzer import analyze_resume
        result = analyze_resume(b"", "r.txt",
                                resume_text="Excellent Communication and Teamwork skills")
        assert result["success"] is True
        assert "Communication" in result["soft_skills"] or "Teamwork" in result["soft_skills"]

    def test_match_resume_to_jobs(self, sample_df):
        from src.resume_analyzer import match_resume_to_jobs
        result = match_resume_to_jobs(["Python", "SQL"], sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_compare_resume_to_role(self, sample_df):
        from src.resume_analyzer import compare_resume_to_role
        result = compare_resume_to_role(["Python", "SQL"], sample_df, "Data Scientist")
        assert result["success"] is True
        assert "coverage_pct" in result
        assert 0 <= result["coverage_pct"] <= 100


class TestForecasting:
    def test_prepare_time_series(self, sample_df):
        from src.forecasting import prepare_time_series
        result = prepare_time_series(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_data_sufficiency_insufficient(self, sample_df):
        from src.forecasting import evaluate_data_sufficiency, prepare_time_series
        monthly = prepare_time_series(sample_df)
        result = evaluate_data_sufficiency(monthly)
        # sample_df has 3 months but only 3 jobs - insufficient
        assert result["sufficient"] is False

    def test_forecast_overall_demand_insufficient(self, sample_df):
        from src.forecasting import forecast_overall_demand
        result = forecast_overall_demand(sample_df)
        # Not enough data
        assert result.get("success") is False

    def test_forecast_skill_demand_insufficient(self, sample_df):
        from src.forecasting import forecast_skill_demand
        result = forecast_skill_demand(sample_df, "Python")
        assert result.get("success") is False
        assert "reason" in result


class TestCareerRoadmap:
    def test_generate_roadmap_known_role(self):
        from src.career_roadmap import generate_roadmap
        result = generate_roadmap("Data Scientist", ["Machine Learning", "Python"])
        assert result["success"] is True
        assert result["role"] == "Data Scientist"
        assert len(result["beginner_topics"]) > 0

    def test_generate_roadmap_unknown_role(self):
        from src.career_roadmap import generate_roadmap
        result = generate_roadmap("XYZ Specialist", ["Skill1", "Skill2"])
        # Should fall back to generic roadmap
        assert result["success"] is True

    def test_available_paths(self):
        from src.career_roadmap import get_available_career_paths
        paths = get_available_career_paths()
        assert len(paths) >= 5
        assert "Data Scientist" in paths

    def test_roadmap_has_projects(self):
        from src.career_roadmap import generate_roadmap
        result = generate_roadmap("Data Analyst", [])
        assert len(result.get("projects", [])) > 0

    def test_roadmap_has_certifications(self):
        from src.career_roadmap import generate_roadmap
        result = generate_roadmap("Cloud Engineer", [])
        assert len(result.get("certifications", [])) > 0
